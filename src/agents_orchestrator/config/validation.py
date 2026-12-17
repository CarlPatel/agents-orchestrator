"""Structural checks. Never forward parser messages containing input values."""

import json
from difflib import get_close_matches
from pathlib import Path

from jsonschema import Draft202012Validator


def validators(root: Path) -> dict[str, Draft202012Validator]:
    result = {}
    for kind in ("config", "role", "skill", "runtimes/codex"):
        schema = json.loads((root / f"{kind}.json").read_text(encoding="utf-8"))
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
