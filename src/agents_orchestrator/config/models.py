"""Values shared by validation and generation."""

from collections.abc import Mapping
from dataclasses import dataclass

from ..runtimes.codex import CodexSettings


@dataclass(frozen=True, order=True)
class Diagnostic:
    layer: str
    path: str
    field: str
    code: str
    message: str


class InvalidConfig(Exception):
    def __init__(self, errors: list[Diagnostic]):
        self.errors = tuple(sorted(set(errors)))
        super().__init__(f"{len(self.errors)} configuration errors")


@dataclass(frozen=True)
class Permissions:
    write: bool
    delegate: bool


@dataclass(frozen=True)
class Role:
    name: str
    description: str
    instructions: str
    skills: tuple[str, ...]
    permissions: Permissions


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    instructions: str


@dataclass(frozen=True)
class GitHub:
    pr_base: str
    branch_prefix: str
    sandbox_prefix: str
    draft: bool


@dataclass(frozen=True)
class Linear:
    team: str


@dataclass(frozen=True)
class Source:
    layer: str
    path: str
    action: str


@dataclass(frozen=True)
class ResolvedConfig:
    schema_version: int
    project: str | None
    roles: Mapping[str, Role]
    skills: Mapping[str, Skill]
    integrations: Mapping[str, GitHub | Linear]
    runtimes: Mapping[str, Mapping[str, CodexSettings]]
    sources: Mapping[str, tuple[Source, ...]]
