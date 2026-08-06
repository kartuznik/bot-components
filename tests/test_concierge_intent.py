"""Concierge intent pos/neg + layer/pending."""

from bot_components.concierge import (
    CONCIERGE_CALLBACK,
    PendingConciergeStore,
    apply_concierge_layer,
    concierge_intent,
)


def test_intent_positive():
    assert concierge_intent("подбери отель в Сочи") is True
    assert concierge_intent("сколько стоит билет в Москву") is True
    assert concierge_intent("поищи варианты аренды") is True


def test_intent_negative():
    assert concierge_intent("что такое теорема Пифагора") is False
    assert concierge_intent("объясни определение интеграла") is False


def test_intent_neutral_false():
    assert concierge_intent("привет как дела") is False


def test_apply_layer_saves_pending_and_button():
    store = PendingConciergeStore()
    buttons, generic = apply_concierge_layer(
        42,
        "подбери билеты на пятницу",
        [],
        enabled=True,
        store=store,
        is_generic=True,
    )
    assert generic is False
    assert store.get(42) == "подбери билеты на пятницу"
    assert any(b["callback_data"] == CONCIERGE_CALLBACK for b in buttons)


def test_apply_layer_disabled_noop():
    store = PendingConciergeStore()
    buttons, generic = apply_concierge_layer(
        1,
        "подбери отель",
        [{"text": "x", "callback_data": "other"}],
        enabled=False,
        store=store,
        is_generic=True,
    )
    assert generic is True
    assert store.get(1) is None
    assert buttons[0]["callback_data"] == "other"
