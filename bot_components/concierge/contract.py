"""Prompt/callback contract shared with the host LLM agent."""

from __future__ import annotations

# Stable callback_data for the host bot's inline button (≤ 64 bytes).
CONCIERGE_CALLBACK = "concierge_run"

DEFAULT_CONCIERGE_BUTTON_TEXT = "Да, поищи и собери варианты 🔎"

# Drop into system / style prompt when concierge is enabled.
CONCIERGE_PROMPT_HINT = (
    "Если предлагаешь помощь действием (подбор, цены, билеты, отели и т.п.) — добавь "
    "РОВНО одну кнопку согласия с callback_data строго латиницей: concierge_run "
    "(без пробелов и кириллицы в callback_data)."
)
