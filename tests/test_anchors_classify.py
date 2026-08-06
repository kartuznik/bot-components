"""Classify «запомни» vs «сохрани»."""

from bot_components.anchors.bookmarks import classify_anchor_command
from bot_components.anchors.templates import classify_save_template_command


def test_remember_is_anchor():
    ok, reason, _title = classify_anchor_command("запомни это")
    assert ok is True
    assert reason.startswith("create:")


def test_remember_phrase_not_confused_with_plain_text():
    ok, reason, _ = classify_anchor_command("просто болтаем ни о чём")
    assert ok is False
    assert reason == ""


def test_save_is_template():
    ok, reason = classify_save_template_command("сохрани это")
    assert ok is True
    assert "phrase" in reason or "fuzzy" in reason


def test_save_standalone():
    ok, reason = classify_save_template_command("сохрани")
    assert ok is True


def test_list_bookmarks():
    ok, reason, _ = classify_anchor_command("покажи якоря")
    assert ok and reason == "list"


def test_list_templates():
    from bot_components.anchors.templates.classify import looks_like_list_templates_command

    assert looks_like_list_templates_command("покажи шаблоны") is True
