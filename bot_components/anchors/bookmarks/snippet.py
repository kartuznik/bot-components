"""Snippet builder — host injects conversation history via protocol."""

from __future__ import annotations

import logging
import re
from typing import Protocol

from bot_components.anchors.bookmarks.classify import MAX_ANCHOR_TITLE_LEN
from bot_components.anchors.bookmarks.store import MAX_SNIPPET_LEN

logger = logging.getLogger(__name__)


class ConversationHistoryProvider(Protocol):
    """
    Host-provided history access.

    ``last_assistant`` → (message_id, content) or None.
    ``messages_before`` → list of {role, content} newer-first or older-first —
    implementation should return up to ``limit`` messages with id < message_id,
    ordered newest-first.
    """

    def last_assistant(self, user_id: int) -> tuple[int, str] | None: ...

    def messages_before(
        self, user_id: int, before_id: int, *, limit: int = 12
    ) -> list[dict[str, str]]: ...


def auto_title_anchor(snippet: str, fallback: str = "Якорь") -> str:
    line = (snippet or "").strip().split("\n", 1)[0].strip()
    line = re.sub(r"^\s*ты:\s*", "", line, flags=re.IGNORECASE)
    line = re.sub(r"\s+", " ", line)
    if not line:
        return fallback[:MAX_ANCHOR_TITLE_LEN]
    if len(line) > 72:
        line = line[:69] + "…"
    return line[:MAX_ANCHOR_TITLE_LEN]


def build_anchor_snippet_and_ref(
    user_id: int,
    history: ConversationHistoryProvider,
    *,
    assistant_label: str = "Бот",
) -> tuple[str | None, int | None, str]:
    """
    Build (snippet, message_ref, draft_title) from host history.

    ``assistant_label`` replaces product-specific names (e.g. «Кузьма»).
    """
    try:
        last = history.last_assistant(user_id)
        if not last:
            return None, None, "Якорь"
        aid, asst = last
        asst = (asst or "").strip()
        prev = history.messages_before(user_id, aid, limit=12)
        user_chunks: list[str] = []
        for r in prev:
            role = str(r.get("role") or "")
            if role == "user":
                c = (r.get("content") or "").strip()
                if c:
                    user_chunks.append(c)
                if len(user_chunks) >= 2:
                    break
            elif role == "assistant":
                break
        user_chunks.reverse()
        parts: list[str] = []
        for u in user_chunks:
            parts.append(f"Ты: {u}")
        parts.append(f"{assistant_label}: {asst}")
        snippet = "\n\n".join(parts).strip()
        if len(snippet) > MAX_SNIPPET_LEN:
            snippet = snippet[-MAX_SNIPPET_LEN:]
            if not snippet.startswith("…"):
                snippet = "…" + snippet.lstrip()
        draft = user_chunks[-1] if user_chunks else asst
        draft_line = draft.split("\n", 1)[0].strip()
        if len(draft_line) > 80:
            draft_line = draft_line[:77] + "…"
        return snippet, aid, draft_line or "Якорь"
    except Exception as exc:
        logger.exception("build_anchor_snippet: %s", exc)
        return None, None, "Якорь"
