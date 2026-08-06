"""Env flag helpers for CONCIERGE_ENABLED (and similar)."""

from __future__ import annotations

import os


def parse_bool_env(name: str, default: bool = True) -> bool:
    """Parse 1/true/yes/on/да as True; 0/false/no/off/нет as False; empty → default."""
    raw = os.getenv(name, "").strip().lower()
    if not raw:
        return default
    if raw in ("1", "true", "yes", "on", "да"):
        return True
    if raw in ("0", "false", "no", "off", "нет"):
        return False
    return default


def is_concierge_enabled(*, env_name: str = "CONCIERGE_ENABLED", default: bool = True) -> bool:
    """Read concierge feature flag from environment."""
    return parse_bool_env(env_name, default)
