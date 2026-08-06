"""Concierge intent classification (RU heuristics, no LLM)."""

from __future__ import annotations

# Action-help intent (booking, prices, variants) — not pure explanation.
_CONCIERGE_POS: tuple[str, ...] = (
    "найди ",
    "найти ",
    "подбери",
    "подобрать",
    "сравни",
    "сравнить",
    " вариант",
    "варианты",
    "где купить",
    "сколько стоит",
    "стоят билеты",
    "сеанс",
    "расписан",
    "заброниру",
    "отель",
    "билет",
    "билеты",
    "поехать",
    "съездить",
    "в отпуск",
    "отпуск",
    "куда поехать",
    "куда съездить",
    "что посмотреть",
    "что послушать",
    "посоветуй",
    "рекомендуй",
    "актуальн",
    "свежие цен",
    "проверь в интернете",
    "поищи ",
    "топ-3",
    "топ 3",
    "топ три",
    "заказать",
    "доставк",
    "аренд",
    "инвест",
    "акции ",
    "котировк",
)

_CONCIERGE_NEG: tuple[str, ...] = (
    "что такое ",
    "объясни ",
    "расскажи про",
    "в чем суть",
    "в чём суть",
    "докажи",
    "теорема",
    "определение",
    "доказательств",
    "выведи формулу",
    "докажи что",
    "как доказать",
    "доказать что",
    "выведи ",
    "лемма",
    "аксиом",
)


def concierge_intent(user_text: str) -> bool:
    """
    True if the user likely wants actionable help (search / pick / book).

    Positive markers win first; then negatives force False; otherwise False.
    """
    t = (user_text or "").lower().replace("ё", "е")
    if any(p in t for p in _CONCIERGE_POS):
        return True
    if any(n in t for n in _CONCIERGE_NEG):
        return False
    return False
