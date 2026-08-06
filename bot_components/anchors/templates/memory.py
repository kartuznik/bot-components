"""Narrow memory protocol for saving the last assistant reply."""

from __future__ import annotations

from typing import Protocol


class LastAssistantReplyProvider(Protocol):
    """Host implements: return last assistant text for user, or None."""

    def get_last_assistant_reply(self, user_id: int) -> str | None: ...


def get_last_assistant_reply(
    provider: LastAssistantReplyProvider, user_id: int
) -> str | None:
    """Adapter that calls the host protocol."""
    return provider.get_last_assistant_reply(user_id)
