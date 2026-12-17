"""Structural checks. Never forward parser messages containing input values."""

import json
from dataclasses import fields as model_fields
from difflib import get_close_matches
from pathlib import Path

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from .models import GitHub, Linear, Permissions, Role
from ..runtimes.codex import CodexSettings


class IncompatibleSchema(ValueError):
    def __init__(self, kind):
        self.path = f"schemas/v1/{kind}.json"
        super().__init__(f"Incompatible toolkit schema {self.path}")


def check_references(kind, schema):
    # V1 uses only direct references to local, non-recursive definitions.
    allowed = {f"#/$defs/{name}" for name in schema.get("$defs", {})}

    def walk(node, in_defs=False):
        if isinstance(node, list):
            for child in node:
                walk(child, in_defs)
        elif isinstance(node, dict):
            if "$dynamicRef" in node or ("$ref" in node and (in_defs or node["$ref"] not in allowed)):
                raise IncompatibleSchema(kind)
            for key, child in node.items():
                walk(child, in_defs or key == "$defs")

    walk(schema)


def check_contract(kind, schema):
    def names(model):
        return {field.name for field in model_fields(model)}

    # A valid JSON Schema (even {}) need not describe a usable v1 table.
    def table(node, keys, required=None):
        if (node.get("type") != "object" or node.get("additionalProperties") is not False
                or set(node["properties"]) != set(keys)
                or set(node.get("required", [])) != set(keys if required is None else required)):
            raise IncompatibleSchema(kind)
        return node["properties"]

    if kind == "config":
        fields = table(schema, ("schema_version", "project", "github", "linear", "role_instructions"),
                       ("schema_version",))
        table(fields["project"], ("name",))
        table(fields["linear"], names(Linear))
        table(fields["role_instructions"]["additionalProperties"], ("append",))
        github = table(fields["github"], names(GitHub), ())
        defaults = {key: spec["default"] for key, spec in github.items()}
        if not Draft202012Validator(schema).is_valid({"schema_version": 1, "github": defaults}):
            raise IncompatibleSchema(kind)
    elif kind == "role":
        fields = table(schema, names(Role))
        table(fields["permissions"], names(Permissions))
    elif kind == "skill":
        table(schema, ("name", "description"))
    else:
        fields = table(schema, ("roles",))
        table(fields["roles"]["additionalProperties"], names(CodexSettings), ())


def validators(root: Path) -> dict[str, Draft202012Validator]:
    result = {}
    for kind in ("config", "role", "skill", "runtimes/codex"):
        try:
            schema = json.loads((root / f"{kind}.json").read_text(encoding="utf-8"))
            Draft202012Validator.check_schema(schema)
            if not isinstance(schema, dict):
                raise IncompatibleSchema(kind)
            check_references(kind, schema)
            check_contract(kind, schema)
        except (SchemaError, KeyError, AttributeError, TypeError, ValueError) as exc:
            raise IncompatibleSchema(kind) from exc
        result[kind] = Draft202012Validator(schema)
    return result


def field_path(parts):
    result = ""
    for part in parts:
        if isinstance(part, int):
            result += f"[{part}]"
        else:
            result += ("." if result else "") + part
    return result or "$"


def issues(validator, data, kind):
    if kind == "config" and "schema_version" in data:
        if type(data["schema_version"]) is not int:
            yield "schema_version", "type", "Expected a TOML integer."
        elif data["schema_version"] != 1:
            yield "schema_version", "version", "Expected schema version 1."
            return

    for error in validator.iter_errors(data):
        # Use only schema keywords and field paths, never error.message or instance repr.
        path = list(error.absolute_path)
        field = field_path(path)
        rule = error.validator
        if field == "schema_version":
            continue
        if rule == "additionalProperties":
            unknown = error.instance.keys() - error.schema["properties"].keys()
            for key in sorted(unknown):
                message = "Unknown field. Remove it or check the spelling."
                matches = get_close_matches(key, error.schema["properties"], n=1, cutoff=0.75)
                if key.lower() in {"token", "password", "secret", "api_key"}:
                    message = "Unknown field. Keep credentials outside configuration."
                elif matches:
                    message = f"Unknown field. Use {matches[0]}."
                yield field_path(path + [key]), "unknown", message
        elif rule == "required":
            for key in error.validator_value:
                if key in error.instance:
                    continue
                missing = field_path(path + [key])
                message = f"Provide the required field {key}."
                if missing == "linear.team":
                    message = "Provide a team or omit the Linear section."
                elif kind == "skill" and key == "description":
                    message = "Provide a nonblank skill description."
                elif kind == "role" and key == "description":
                    message = "A replacement must include its own description."
                yield missing, "required", message
        elif rule == "type":
            expected = error.validator_value
            message = f"Expected type {expected}."
            if expected == "boolean":
                message = "Expected a boolean. Use true or false."
            yield field, "type", message
        elif rule == "uniqueItems":
            yield field, "duplicate", "List each skill only once."
        elif rule == "minProperties":
            yield field, "required", "Provide model or reasoning_effort."
        elif rule == "pattern" and error.validator_value == r"\S":
            yield field, "blank", "Provide nonblank text."
        elif rule == "pattern":
            if "propertyNames" in error.absolute_schema_path:
                field = field_path(path + [error.instance])
            yield field, "name", "Use a lowercase name starting with a letter."
        else:
            yield field, "invalid", "Check the v1 schema for this field."
