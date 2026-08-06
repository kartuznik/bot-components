"""Anchors module: conversation bookmarks («запомни») + reply templates («сохрани»)."""

from __future__ import annotations

from bot_components.anchors.bookmarks import (
    classify_anchor_command,
    ensure_anchors_schema,
    insert_anchor,
    list_anchor_rows,
)
from bot_components.anchors.templates import (
    classify_save_template_command,
    ensure_templates_schema,
    insert_template,
    list_template_rows,
)

__all__ = [
    "classify_anchor_command",
    "classify_save_template_command",
    "ensure_anchors_schema",
    "ensure_templates_schema",
    "insert_anchor",
    "insert_template",
    "list_anchor_rows",
    "list_template_rows",
]
