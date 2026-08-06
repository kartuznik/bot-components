"""Classify «запомни…» / bookmark commands."""

from __future__ import annotations

import re

MAX_ANCHOR_TITLE_LEN = 200

_ANCHOR_REMEMBER_PHRASES: tuple[str, ...] = (
    "запомни этот момент",
    "запомни этот ответ",
    "запомни это сообщение",
    "запомни мое сообщение",
    "запомни моё сообщение",
    "запомни мой текст",
    "запомни ответ",
    "запомни сообщение",
    "запомни обсуждение",
    "запомни разговор",
    "запомни тему",
    "запомни это",
    "запомни",
)


def _norm(s: str) -> str:
    t = (s or "").strip().lower().replace("ё", "е")
    return re.sub(r"\s+", " ", t)


def parse_delete_anchor_title(text: str) -> str | None:
    raw = (text or "").strip()
    if not raw:
        return None
    m = re.match(
        r"^(?:удали|удалить)\s+якорь\s+(.+)$",
        raw,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if not m:
        return None
    name = m.group(1).strip()
    if (name.startswith('"') and name.endswith('"')) or (
        name.startswith("'") and name.endswith("'")
    ):
        name = name[1:-1].strip()
    if name.startswith("«") and name.endswith("»"):
        name = name[1:-1].strip()
    return name[:MAX_ANCHOR_TITLE_LEN] if name else ""


def looks_like_list_anchors_command(text: str) -> bool:
    t = _norm(text)
    if not t:
        return False
    if t in {"покажи якоря", "мои якоря", "список якорей", "закладки", "мои закладки"}:
        return True
    return t.startswith("/bookmarks")


def _extract_quoted(text: str) -> str | None:
    for pat in (
        r"«([^»]{1,200})»",
        r'"([^"]{1,200})"',
        r"'([^']{1,200})'",
    ):
        m = re.search(pat, text)
        if m:
            s = m.group(1).strip()
            if s:
                return s[:MAX_ANCHOR_TITLE_LEN]
    return None


def _extract_after_colon_prefix(t: str, prefixes: tuple[str, ...]) -> str | None:
    for p in prefixes:
        if t.startswith(p):
            rest = t[len(p) :].strip()
            if rest:
                q = _extract_quoted(rest) or rest.split("—", 1)[0].strip()
                return q[:MAX_ANCHOR_TITLE_LEN] if q else None
    return None


def classify_anchor_command(text: str) -> tuple[bool, str, str | None]:
    """
    (matched, reason, title).
    title: hint for create, name for delete, None for list.
    """
    raw = (text or "").strip()
    if not raw:
        return False, "", None

    del_parsed = parse_delete_anchor_title(text)
    if del_parsed is not None:
        if not del_parsed.strip():
            return True, "delete_empty", None
        return True, "delete", del_parsed.strip()

    if looks_like_list_anchors_command(text):
        return True, "list", None

    t = _norm(text)

    for p in sorted(_ANCHOR_REMEMBER_PHRASES, key=len, reverse=True):
        if p in t:
            return True, f"create:phrase:{p}", _extract_quoted(raw)

    if "сохрани это обсуждение" in t or "сохранить это обсуждение" in t:
        return True, "create:save_discussion", _extract_quoted(raw)

    title_colon = _extract_after_colon_prefix(
        t,
        ("якорь:", "закладка:", "закладки:", "anchor:"),
    )
    if title_colon is not None:
        return True, "create:colon", title_colon
    if t.startswith("якорь ") and len(t) > len("якорь "):
        rest = t[len("якорь ") :].strip()
        if rest:
            return True, "create:anchor_space", rest[:MAX_ANCHOR_TITLE_LEN]

    if "поставь якорь" in t or "поставь закладку" in t:
        hint = _extract_after_colon_prefix(t, ("поставь якорь:", "поставь закладку:"))
        if hint is None:
            hint = _extract_quoted(raw)
        return True, "create:place_anchor", hint

    m_ret = re.match(
        r"^\s*верн[её]мся\s+к\s+(.+)$",
        raw.strip(),
        flags=re.IGNORECASE | re.DOTALL,
    )
    if m_ret:
        rest = m_ret.group(1).strip()
        q = _extract_quoted(rest) or rest.strip(" —:-")
        if q:
            return True, "create:return_to", q[:MAX_ANCHOR_TITLE_LEN]

    return False, "", None
