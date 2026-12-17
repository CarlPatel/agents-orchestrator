"""One read-only resolution path for validation and generation."""

from dataclasses import replace
from pathlib import Path
from types import MappingProxyType

from ..runtimes.codex import CodexSettings
from .loader import Layer
from .models import GitHub, InvalidConfig, Linear, Permissions, ResolvedConfig, Role, Skill, Source
from .validation import validators


def resolve(project: Path, *, toolkit: Path) -> ResolvedConfig:
    """Resolve a consumer using the trusted toolkit checkout containing the script."""
    toolkit = toolkit.resolve()
    schemas = validators(toolkit / "schemas/v1")
    errors = []
    shared = Layer("defaults", toolkit / "defaults", schemas, errors)
    local = Layer("project", project.resolve() / ".orchestrator-local", schemas, errors)
    shared.load()
    local.load()

    sources = {}

    def record(key, layer, path, action=None):
        previous = sources.get(key, ())
        action = action or ("replace" if previous else "define")
        sources[key] = previous + (Source(layer.name, path, action),)

    roles, skills, settings = {}, {}, {}
    for layer in (shared, local):
        for name, data in layer.skills.items():
            skills[name] = Skill(**data)
            record(f"skills.{name}", layer, f"skills/{name}/skill.toml")
            record(f"skills.{name}.instructions", layer, f"skills/{name}/instructions.md")
        for name, data in layer.roles.items():
            roles[name] = Role(name, data["description"], data["instructions"],
                               tuple(data["skills"]), Permissions(**data["permissions"]))
            record(f"roles.{name}", layer, f"roles/{name}.toml")
        for name, data in layer.runtime.items():
            settings[name] = CodexSettings(**data)
            record(f"runtimes.codex.roles.{name}", layer, "runtimes/codex.toml")

    # An unreadable definition is not evidence that a reference to it is unknown.
    failed_paths = {e.path for e in errors}

    def unknown_role(name):
        return name not in roles and failed_paths.isdisjoint({".", "roles", f"roles/{name}.toml"})

    def unknown_skill(name):
        return name not in skills and failed_paths.isdisjoint(
            {".", "skills", f"skills/{name}/skill.toml", f"skills/{name}/instructions.md"}
        )

    for name, role in roles.items():
        owner = local if name in local.roles else shared
        path = f"roles/{name}.toml"
        if role.permissions.delegate and name != "coordinator":
            owner.error(path, "permissions.delegate", "permission", "Only coordinator may delegate.")
        if role.permissions.write and name in ("reviewer", "tester", "coordinator"):
            owner.error(path, "permissions.write", "permission", f"{name.title()} must remain read-only.")
        for index, skill in enumerate(role.skills):
            if unknown_skill(skill):
                owner.error(path, f"skills[{index}]", "reference", f"Unknown skill {skill}.")

    for name in settings:
        if unknown_role(name):
            owner = local if name in local.runtime else shared
            owner.error("runtimes/codex.toml", f"roles.{name}", "reference", f"Unknown role {name}.")

    config = local.config
    for name, entry in config.get("role_instructions", {}).items():
        if name not in roles:
            if unknown_role(name):
                local.error("config.toml", f"role_instructions.{name}", "reference", f"Unknown role {name}.")
            continue
        role = roles[name]
        text = role.instructions.rstrip("\r\n") + "\n\n" + entry["append"].lstrip("\r\n")
        roles[name] = replace(role, instructions=text)
        record(f"roles.{name}.instructions", local, "config.toml", "append")

    if errors:
        raise InvalidConfig(errors)

    integrations = {}
    if "github" in config:
        fields = schemas["config"].schema["properties"]["github"]["properties"]
        defaults = {key: spec["default"] for key, spec in fields.items()}
        integrations["github"] = GitHub(**(defaults | config["github"]))
    if "linear" in config:
        integrations["linear"] = Linear(**config["linear"])
    for section in ("schema_version", "project", *integrations):
        if section in config:
            record(section, local, "config.toml")

    runtimes = {"codex": MappingProxyType(settings)} if settings else {}
    return ResolvedConfig(
        config["schema_version"], config.get("project", {}).get("name"),
        MappingProxyType(roles), MappingProxyType(skills), MappingProxyType(integrations),
        MappingProxyType(runtimes), MappingProxyType(sources),
    )
