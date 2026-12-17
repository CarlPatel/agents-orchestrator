"""Codex configuration only. No model discovery or agent execution."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CodexSettings:
    model: str | None = None
    reasoning_effort: str | None = None
