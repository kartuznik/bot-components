"""Reply templates («сохрани»)."""

from __future__ import annotations

from bot_components.anchors.templates.classify import (
    classify_save_template_command,
    looks_like_list_templates_command,
)
from bot_components.anchors.templates.keyboards import (
    build_template_view_keyboard,
    build_templates_list_keyboard,
    format_template_body,
    is_template_callback,
    parse_template_callback,
)
from bot_components.anchors.templates.memory import (
    LastAssistantReplyProvider,
    get_last_assistant_reply,
)
from bot_components.anchors.templates.schema import ensure_templates_schema
from bot_components.anchors.templates.store import (
    delete_template_by_id,
    delete_template_by_title,
    get_template,
    insert_template,
    list_template_rows,
)

__all__ = [
    "LastAssistantReplyProvider",
    "build_template_view_keyboard",
    "build_templates_list_keyboard",
    "classify_save_template_command",
    "delete_template_by_id",
    "delete_template_by_title",
    "ensure_templates_schema",
    "format_template_body",
    "get_last_assistant_reply",
    "get_template",
    "insert_template",
    "is_template_callback",
    "list_template_rows",
    "looks_like_list_templates_command",
    "parse_template_callback",
]
