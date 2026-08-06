"""Inline keyboards for bookmarks (optional aiogram dependency)."""

from __future__ import annotations

CB_ANCHOR_LIST = "anchor:l"
CB_ANCHOR_OPEN_PREFIX = "anchor:o:"
CB_ANCHOR_DEL_PREFIX = "anchor:d:"


def is_anchor_callback(data: str) -> bool:
    d = data or ""
    return d == CB_ANCHOR_LIST or d.startswith(CB_ANCHOR_OPEN_PREFIX) or d.startswith(
        CB_ANCHOR_DEL_PREFIX
    )


def parse_anchor_callback(data: str) -> tuple[str, int | None]:
    d = data or ""
    if d == CB_ANCHOR_LIST:
        return "list", None
    if d.startswith(CB_ANCHOR_OPEN_PREFIX):
        rest = d[len(CB_ANCHOR_OPEN_PREFIX) :]
        try:
            return "open", int(rest)
        except ValueError:
            return "open", None
    if d.startswith(CB_ANCHOR_DEL_PREFIX):
        rest = d[len(CB_ANCHOR_DEL_PREFIX) :]
        try:
            return "delete", int(rest)
        except ValueError:
            return "delete", None
    return "", None


def format_anchor_message(row: dict) -> str:
    title = str(row.get("title") or "Якорь")
    body = (row.get("context_snippet") or "").strip()
    if len(body) > 3500:
        body = body[:3490] + "\n…"
    return (
        f"🔖 Якорь «{title}»:\n\n{body}\n\n"
        f"Продолжи тему в чате — контекст уже под рукой."
    )


def _button_title(title: str) -> str:
    t = (title or "Якорь").replace("\n", " ").strip()
    if len(t) > 40:
        t = t[:37] + "…"
    return f"🔖 {t}"


def build_anchors_list_keyboard(rows: list[dict]):
    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

    buttons: list[list[InlineKeyboardButton]] = []
    for r in rows:
        aid = int(r["id"])
        title = str(r["title"])
        cb = f"{CB_ANCHOR_OPEN_PREFIX}{aid}"
        if len(cb.encode("utf-8")) > 64:
            continue
        buttons.append([InlineKeyboardButton(text=_button_title(title), callback_data=cb)])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def build_anchor_view_keyboard(anchor_id: int):
    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🗑 Удалить",
                    callback_data=f"{CB_ANCHOR_DEL_PREFIX}{anchor_id}",
                ),
                InlineKeyboardButton(
                    text="📌 Ещё якоря",
                    callback_data=CB_ANCHOR_LIST,
                ),
            ]
        ]
    )
