"""Merge / inject concierge button into LLM button payloads."""

from __future__ import annotations

import logging

from bot_components.concierge.contract import CONCIERGE_CALLBACK, DEFAULT_CONCIERGE_BUTTON_TEXT
from bot_components.concierge.intent import concierge_intent
from bot_components.concierge.pending import PendingConciergeStore

logger = logging.getLogger(__name__)


def apply_concierge_layer(
    user_id: int,
    user_text: str,
    buttons: list[dict[str, str]] | None,
    *,
    enabled: bool,
    store: PendingConciergeStore,
    is_generic: bool = False,
    button_text: str = DEFAULT_CONCIERGE_BUTTON_TEXT,
) -> tuple[list[dict[str, str]], bool]:
    """
    Normalize buttons; if intent or model already offered concierge_run —
    keep pending query and ensure exactly one concierge button.

    Returns (buttons, is_generic). When concierge applies, is_generic is forced False.
    """
    if not enabled:
        return list(buttons or []), is_generic

    raw: list[dict[str, str]] = []
    for b in buttons or []:
        cd = str(b.get("callback_data", "")).strip()
        if "concierge" in cd.lower().replace(" ", ""):
            cd = CONCIERGE_CALLBACK
        raw.append(
            {
                "text": str(b.get("text", "")).strip()[:64],
                "callback_data": cd[:64],
            }
        )

    has_cb = any(b.get("callback_data") == CONCIERGE_CALLBACK for b in raw)
    intent = concierge_intent(user_text)
    if not intent and not has_cb:
        store.clear(user_id)
        return raw, is_generic

    store.set(user_id, user_text)
    logger.info(
        "concierge: pending saved user_id=%s intent=%s model_button=%s",
        user_id,
        intent,
        has_cb,
    )

    others = [b for b in raw if b.get("callback_data") != CONCIERGE_CALLBACK][:2]
    conc = next((b for b in raw if b.get("callback_data") == CONCIERGE_CALLBACK), None)
    if conc is None:
        conc = {"text": button_text[:64], "callback_data": CONCIERGE_CALLBACK}
    return (others + [conc])[:3], False
