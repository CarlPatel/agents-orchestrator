"""Discover v1 source files without scanning unrelated project content."""

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from .models import Diagnostic
from .validation import issues


@dataclass
class Layer:
    name: str
    root: Path
    validators: dict
    errors: list[Diagnostic]
    config: dict = field(default_factory=dict)
    roles: dict = field(default_factory=dict)
    skills: dict = field(default_factory=dict)
    runtime: dict = field(default_factory=dict)
    # Diagnostic-only inputs never participate in merging or model construction.
    role_checks: dict = field(default_factory=dict)
    reference_checks: list = field(default_factory=list)

    def error(self, path, key, code, message):
        self.errors.append(Diagnostic(self.name, str(path), key, code, message))

    def checked(self, relative):
        path = self.root / relative
        try:
            resolved = path.resolve()
        except (RuntimeError, OSError):
            resolved = None
        if resolved is None or not resolved.is_relative_to(self.root):
            self.error(relative, "$", "path", "Keep definitions inside their source root.")
            return None
        if path.is_symlink() and not resolved.exists():
            self.error(relative, "$", "path", "Repair the broken symbolic link.")
            return None
        return resolved

    def read(self, relative, missing):
        path = self.checked(relative)
        if path is None:
            return None
        if not path.is_file():
            self.error(relative, "$", "missing", missing)
            return None
        try:
            return path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            self.error(relative, "$", "encoding", "Provide UTF-8 text.")
            return None

    def table(self, relative, kind):
        text = self.read(relative, f"Provide {relative}.")
        if text is None:
            return None
        try:
            data = tomllib.loads(text)
        except (ValueError, RecursionError):
            self.error(relative, "$", "syntax", "Invalid TOML.")
            return None
        failures = list(issues(self.validators[kind], data, kind))
        for failure in failures:
            self.error(relative, *failure)
        if failures:
            self.collect_checks(relative, kind, data, failures)
            return None
        return data

    def collect_checks(self, path, kind, data, failures):
        """Keep only independently checkable inputs from an invalid table."""
        fields = {key for key, _, _ in failures}
        if kind == "role" and "name" not in fields and data.get("name") == path.stem:
            self.role_checks[path.stem] = (data, fields)
        elif kind in ("config", "runtimes/codex"):
            if kind == "config" and "schema_version" in fields:
                return
            group = "role_instructions" if kind == "config" else "roles"
            entries = data.get(group)
            if isinstance(entries, dict):
                for name in entries:
                    key = f"{group}.{name}"
                    if not any(f == key or f.startswith(key + ".") for f in fields):
                        self.reference_checks.append((path, key, name))

    def entries(self, folder):
        directory = self.checked(folder)
        if directory is None or not directory.exists():
            return
        if not directory.is_dir():
            self.error(folder, "$", "path", "Expected a directory.")
            return
        for entry in sorted(directory.iterdir()):
            if not entry.name.startswith("."):
                yield Path(folder) / entry.name

    def definitions(self, kind):
        candidates = []
        for entry in self.entries(kind + "s"):
            if kind == "role":
                if entry.suffix != ".toml":
                    continue
                path, expected = entry, entry.stem
            else:
                target = self.checked(entry)
                if target is None or not target.is_dir():
                    continue
                path, expected = entry / "skill.toml", entry.name
            data = self.table(path, kind)
            if kind == "skill":
                instructions = entry / "instructions.md"
                text = self.read(instructions, f"Provide instructions.md for {expected}.")
                if text is not None and not text.strip():
                    self.error(instructions, "$", "blank", "Provide nonblank skill instructions.")
                if data is not None:
                    data["instructions"] = text
            if data is not None:
                candidates.append((path, expected, data))

        # Prefer the canonical path when reporting a duplicate, regardless of file order.
        result = {}
        seen = {}
        for path, expected, data in sorted(candidates, key=lambda item: item[1] != item[2]["name"]):
            name = data["name"]
            if name in seen:
                self.error(path, "name", "duplicate",
                           f"Duplicate {name} in the {self.name} layer. Also defined in {seen[name]}.")
            elif name != expected:
                location = "directory" if kind == "skill" else "filename stem"
                self.error(path, "name", "name",
                           f"{kind.title()} name must match the {location} {expected}.")
            else:
                result[name] = data
            seen.setdefault(name, path)
        return result

    def load(self):
        if self.root.is_symlink() or (self.root.exists() and not self.root.is_dir()):
            self.error(".", "$", "path", "Use a source directory inside the checkout.")
            return
        if self.name == "project":
            self.config = self.table("config.toml", "config") or {}
        elif not self.root.is_dir():
            self.error(".", "$", "missing", "Restore the toolkit defaults directory.")
            return
        elif (self.root / "config.toml").exists():
            self.error("config.toml", "$", "unexpected", "Only the project supplies config.toml.")
        self.roles = self.definitions("role")
        self.skills = self.definitions("skill")
        for path in self.entries("runtimes"):
            if path.name == "codex.toml":
                data = self.table(path, "runtimes/codex")
                if data is not None:
                    self.runtime = data["roles"]
            elif path.suffix == ".toml":
                self.error(path, "$", "unknown", "Only the Codex runtime is supported.")
