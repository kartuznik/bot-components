"""CRUD templates on tempfile SQLite + memory protocol."""

from bot_components.anchors.templates import (
    delete_template_by_id,
    ensure_templates_schema,
    get_last_assistant_reply,
    get_template,
    insert_template,
    list_template_rows,
)
from bot_components.storage import make_sqlite_factory


class _Mem:
    def __init__(self, text: str) -> None:
        self._text = text

    def get_last_assistant_reply(self, user_id: int) -> str | None:
        return self._text


def test_template_crud(tmp_path):
    factory = make_sqlite_factory(str(tmp_path / "t.db"))
    ensure_templates_schema(factory)

    body = get_last_assistant_reply(_Mem("Ответ бота про погоду"), 9)
    assert body and "погоду" in body

    ok, title = insert_template(factory, 9, "Погода", body, max_per_user=10)
    assert ok is True
    assert title == "Погода"

    rows = list_template_rows(factory, 9)
    assert len(rows) == 1
    tid = int(rows[0]["id"])
    row = get_template(factory, 9, tid)
    assert row and row["content"] == body

    ok_del, removed = delete_template_by_id(factory, 9, tid)
    assert ok_del and removed == "Погода"
    assert list_template_rows(factory, 9) == []


def test_template_empty_content(tmp_path):
    factory = make_sqlite_factory(str(tmp_path / "e.db"))
    ensure_templates_schema(factory)
    ok, msg = insert_template(factory, 1, "x", "  ", 5)
    assert ok is False
    assert "Нечего" in msg
