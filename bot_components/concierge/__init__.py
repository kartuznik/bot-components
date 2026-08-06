"""Concierge: intent classification, pending store, flag, prompt/callback contract.

Does **not** call Tavily, OpenAI, or any external search API — host bot owns that.
"""

from __future__ import annotations

from bot_components.concierge.contract import (
    CONCIERGE_CALLBACK,
    CONCIERGE_PROMPT_HINT,
    DEFAULT_CONCIERGE_BUTTON_TEXT,
)
from bot_components.concierge.flags import is_concierge_enabled, parse_bool_env
from bot_components.concierge.intent import concierge_intent
from bot_components.concierge.layer import apply_concierge_layer
from bot_components.concierge.pending import PendingConciergeStore

__all__ = [
    "CONCIERGE_CALLBACK",
    "CONCIERGE_PROMPT_HINT",
    "DEFAULT_CONCIERGE_BUTTON_TEXT",
    "PendingConciergeStore",
    "apply_concierge_layer",
    "concierge_intent",
    "is_concierge_enabled",
    "parse_bool_env",
]
