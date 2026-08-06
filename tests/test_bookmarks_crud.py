"""CRUD bookmarks on tempfile SQLite."""

import tempfile

from bot_components.anchors.bookmarks import (
    delete_anchor_by_title,
    ensure_anchors_schema,
    get_anchor,
    insert_anchor,
    list_anchor_rows,
)
from bot_components.storage import make_sqlite_factory


def test_bookmark_crud(tmp_path):
    db = tmp_path / "a.db"
    factory = make_sqlite_factory(str(db))
    ensure_anchors_schema(factory)

    ok, title = insert_anchor(factory, 7, "Тема A", "Ты: hi\n\nБот: hello", 101, 25)
    assert ok is True
    assert title == "Тема A"

    rows = list_anchor_rows(factory, 7)
    assert len(rows) == 1
    aid = int(rows[0]["id"])

    row = get_anchor(factory, 7, aid)
    assert row is not None
    assert "hello" in row["context_snippet"]

    ok_del, removed = delete_anchor_by_title(factory, 7, "Тема A")
    assert ok_del and removed == "Тема A"
    assert list_anchor_rows(factory, 7) == []


def test_bookmark_limit(tmp_path):
    factory = make_sqlite_factory(str(tmp_path / "b.db"))
    ensure_anchors_schema(factory)
    assert insert_anchor(factory, 1, "one", "s", 1, 1)[0] is True
    ok, msg = insert_anchor(factory, 1, "two", "s", 2, 1)
    assert ok is False
    assert "Лимит" in msg
