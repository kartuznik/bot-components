"""Classify «сохрани…» template commands (not «запомни» — that is bookmarks)."""

from __future__ import annotations

import logging
import re

logger = logging.getLogger(__name__)

MAX_TITLE_LEN = 200

_STANDALONE_SAVE_WORDS = frozenset({"сохрани", "save", "remember"})

_SAVE_PHRASES_RU = (
    "сохрани это",
    "сохрани его",
    "сохрани ее",
    "сохрани ответ",
    "сохрани сообщение",
    "сохрани текст",
    "сохрани этот ответ",
    "сохрани это сообщение",
    "сохрани мой ответ",
    "сохрани мое сообщение",
    "сохрани нашу переписку",
    "сохрани в шаблоны",
    "сохрани в шаблон",
    "сохрани как шаблон",
    "сохрани в избранное",
    "сохрани это в избранное",
    "сохрани ответ в избранное",
    "сохранить это",
    "сохранить ответ",
    "сохранить сообщение",
    "сохранить текст",
    "сохранить в шаблоны",
    "сохранить в шаблон",
    "сохрани плиз",
    "сохрани pls",
    "сохрани plz",
    "сохрани пж",
    "закинь в шаблоны",
    "закинь в шаблон",
    "положи в шаблоны",
    "положи в шаблон",
    "добавь в шаблоны",
    "добавь в шаблон",
    "добавь это в шаблоны",
    "добавь ответ в шаблоны",
    "добавь сообщение в шаблоны",
    "добавь текст в шаблоны",
    "добавь в избранное",
    "добавь это в избранное",
    "добавь ответ в избранное",
    "добавить в шаблоны",
    "добавить в шаблон",
    "добавить это в шаблоны",
    "сделай шаблоном",
    "сделай это шаблоном",
    "сделай ответ шаблоном",
    "сделай сообщение шаблоном",
    "сделай шаблон",
)

_SAVE_PHRASES_EN = (
    "save this",
    "save this answer",
    "save this message",
    "save the response",
    "save response",
    "save to templates",
    "save to template",
    "save to saved",
    "add to templates",
    "add to template",
    "add to saved",
    "add this to templates",
    "add this to template",
    "please save this",
    "keep this",
    "save pls",
    "save plz",
)

_SAVE_PHRASES_MIX = (
    "save это",
    "save ответ",
    "save сообщение",
    "save текст",
    "сохрани this",
    "add в шаблоны",
    "add в шаблон",
    "keep это",
    "keep ответ",
)

_SAVE_PHRASES = _SAVE_PHRASES_RU + _SAVE_PHRASES_EN + _SAVE_PHRASES_MIX

_FUZZY_TRIGGER_TOKENS = frozenset(
    {
        "сохрани",
        "сохранить",
        "добавь",
        "сделай",
        "добавить",
        "сделать",
        "закинь",
        "положи",
        "save",
        "keep",
        "add",
    }
)
_FUZZY_MARKER_TOKENS = frozenset(
    {
        "это",
        "его",
        "ее",
        "ответ",
        "сообщение",
        "текст",
        "шаблон",
        "шаблоны",
        "шаблоном",
        "избранное",
        "реплику",
        "совет",
        "вывод",
        "результат",
        "заметку",
        "версию",
        "this",
        "that",
        "it",
        "its",
        "answer",
        "message",
        "messages",
        "text",
        "response",
        "templates",
        "template",
        "saved",
        "мой",
        "мое",
        "моя",
        "мою",
        "моего",
        "мои",
        "нашу",
        "pls",
        "plz",
        "плиз",
        "пж",
        "please",
    }
)
_FUZZY_BARE_ONLY = frozenset(
    {"сохрани", "save", "remember", "keep", "pls", "plz", "плиз", "пж", "please"}
)

_LIST_PHRASES = (
    "покажи шаблоны",
    "мои шаблоны",
    "список шаблонов",
    "открой шаблоны",
)


def _norm(s: str) -> str:
    t = (s or "").strip().lower().replace("ё", "е")
    return re.sub(r"\s+", " ", t)


def _tokens_for_intent(t: str) -> list[str]:
    return re.findall(r"[а-яa-z0-9]+", t, flags=re.IGNORECASE)


def classify_save_template_command(text: str) -> tuple[bool, str]:
    """Recognize intent to save last bot reply as a template."""
    t = _norm(text)
    if not t:
        return False, "empty"
    core = re.sub(r"^[\s\u200b\ufeff]+|[\s\u200b\ufeff]+$", "", t).strip()
    core = core.strip("?!.,;:…").strip()
    if core and len(core) <= 12 and core in _STANDALONE_SAVE_WORDS:
        return True, f"phrase:{core}"

    for p in _SAVE_PHRASES:
        if p in t:
            return True, f"phrase:{p}"
    if len(t) > 150:
        return False, "no_fixed_phrase_text_too_long"
    toks = [x.lower().replace("ё", "е") for x in _tokens_for_intent(t)]
    if not toks:
        return False, "no_fixed_phrase_no_tokens"
    st = frozenset(toks)

    if len(t) <= 24 and st <= _FUZZY_BARE_ONLY and (st & {"сохрани", "save", "remember", "keep"}):
        return True, "fuzzy:bare_trigger"
    if len(t) <= 16 and len(toks) == 1 and toks[0] in _STANDALONE_SAVE_WORDS:
        return True, f"fuzzy:single_token:{toks[0]}"

    triggers = st & _FUZZY_TRIGGER_TOKENS
    if not triggers:
        return False, "no_fixed_phrase_no_trigger"

    if triggers <= {"add"} and not (
        st & _FUZZY_MARKER_TOKENS or {"templates", "template", "saved"} & st
    ):
        return False, "no_fixed_phrase_add_without_target"
    if triggers <= {"keep"} and not (st & _FUZZY_MARKER_TOKENS):
        return False, "no_fixed_phrase_keep_without_target"

    markers_hit = st & _FUZZY_MARKER_TOKENS
    if any(x.startswith("переписк") for x in toks):
        markers_hit = markers_hit | frozenset({"переписка"})

    if "в шаблоны" in t and triggers:
        return True, "fuzzy:into_templates"
    if "в избранное" in t and triggers:
        return True, "fuzzy:into_favorites"

    if markers_hit:
        return True, f"fuzzy:trigger+marker:{','.join(sorted(triggers))}"

    if (st & {"добавь", "добавить", "сделай", "сделать"}) and (
        st & {"шаблон", "шаблоны", "шаблоном", "template", "templates"}
    ):
        return True, "fuzzy:add_make+template"

    return False, "no_fixed_phrase"


def looks_like_list_templates_command(text: str) -> bool:
    t = _norm(text)
    if not t:
        return False
    return any(p in t for p in _LIST_PHRASES)


def parse_delete_template_title(text: str) -> str | None:
    raw = (text or "").strip()
    if not raw:
        return None
    m = re.match(
        r"^(?:удали|удалить)\s+шаблон\s+(.+)$",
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
    return name[:MAX_TITLE_LEN] if name else None


def extract_save_title(text: str) -> str | None:
    raw = (text or "").strip()
    if not raw:
        return None
    for pat in (
        r"как\s+«([^»]{1,200})»",
        r'(?:как|название)\s*[«"]([^»"]{1,200})[»"]',
        r"(?:как|название)\s*'([^']{1,200})'",
    ):
        m = re.search(pat, raw, flags=re.IGNORECASE)
        if m:
            title = m.group(1).strip()
            if title:
                return title[:MAX_TITLE_LEN]
    m = re.search(
        r"(?:сохрани|назови|добавь)\s+(?:это\s+)?как\s+(.+)$",
        raw,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if m:
        cand = m.group(1).strip()
        for q in ('"', "'", "«", "»"):
            cand = cand.strip(q)
        cand = cand.rstrip(".,!?")
        if cand and cand.lower() not in ("это", "шаблон", "шаблоном"):
            return cand[:MAX_TITLE_LEN]
    return None


def auto_title_from_content(content: str) -> str:
    line = (content or "").strip().split("\n", 1)[0].strip()
    line = re.sub(r"\s+", " ", line)
    if not line:
        return "Без названия"
    if len(line) > 72:
        line = line[:69] + "…"
    return line
