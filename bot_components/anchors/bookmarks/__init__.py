"""Conversation bookmarks («запомни» / якоря)."""

from __future__ import annotations

from bot_components.anchors.bookmarks.classify import classify_anchor_command
from bot_components.anchors.bookmarks.keyboards import (
    build_anchor_view_keyboard,
    build_anchors_list_keyboard,
    format_anchor_message,
    is_anchor_callback,
    parse_anchor_callback,
)
from bot_components.anchors.bookmarks.schema import ensure_anchors_schema
from bot_components.anchors.bookmarks.snippet import (
    ConversationHistoryProvider,
    auto_title_anchor,
    build_anchor_snippet_and_ref,
)
from bot_components.anchors.bookmarks.store import (
    count_anchors,
    delete_anchor_by_id,
    delete_anchor_by_title,
    get_anchor,
    insert_anchor,
    list_anchor_rows,
)

__all__ = [
    "ConversationHistoryProvider",
    "auto_title_anchor",
    "build_anchor_snippet_and_ref",
    "build_anchor_view_keyboard",
    "build_anchors_list_keyboard",
    "classify_anchor_command",
    "count_anchors",
    "delete_anchor_by_id",
    "delete_anchor_by_title",
    "ensure_anchors_schema",
    "format_anchor_message",
    "get_anchor",
    "insert_anchor",
    "is_anchor_callback",
    "list_anchor_rows",
    "parse_anchor_callback",
]
