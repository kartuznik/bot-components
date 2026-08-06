"""Inline keyboards for templates (optional aiogram dependency)."""

from __future__ import annotations

CB_LIST = "tpl:l"
CB_OPEN_PREFIX = "tpl:o:"
CB_DEL_PREFIX = "tpl:d:"

MAX_DISPLAY_CHARS = 3800


def is_template_callback(data: str) -> bool:
    d = data or ""
    return d == CB_LIST or d.startswith(CB_OPEN_PREFIX) or d.startswith(CB_DEL_PREFIX)


def parse_template_callback(data: str) -> tuple[str, int | None]:
    if data == CB_LIST:
        return "list", None
    if data.startswith(CB_OPEN_PREFIX):
        rest = data[len(CB_OPEN_PREFIX) :]
        try:
            return "open", int(rest)
        except ValueError:
            return "unknown", None
    if data.startswith(CB_DEL_PREFIX):
        rest = data[len(CB_DEL_PREFIX) :]
        try:
            return "delete", int(rest)
        except ValueError:
            return "unknown", None
    return "unknown", None


def format_template_body(content: str) -> str:
    c = (content or "").strip()
    if len(c) <= MAX_DISPLAY_CHARS:
        return c
    return c[: MAX_DISPLAY_CHARS - 40] + "\n\n… (часть текста обрезана для чата)"


def build_templates_list_keyboard(rows: list[dict]):
    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

    if not rows:
        return None
    kb: list[list[InlineKeyboardButton]] = []
    for r in rows:
        tid = int(r["id"])
        label = str(r["title"])
        if len(label) > 56:
            label = label[:53] + "…"
        kb.append(
            [
                InlineKeyboardButton(
                    text=f"📌 {label}",
                    callback_data=f"{CB_OPEN_PREFIX}{tid}",
                )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=kb)


def build_template_view_keyboard(template_id: int):
    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🗑 Удалить",
                    callback_data=f"{CB_DEL_PREFIX}{template_id}",
                ),
                InlineKeyboardButton(
                    text="📚 Ещё шаблоны",
                    callback_data=CB_LIST,
                ),
            ],
        ]
    )
