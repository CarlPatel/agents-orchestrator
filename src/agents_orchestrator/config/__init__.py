"""Shared project configuration API."""

from .models import Diagnostic, InvalidConfig, ResolvedConfig
from .resolver import resolve

__all__ = ["Diagnostic", "InvalidConfig", "ResolvedConfig", "resolve"]
