"""CRUD for conversation_anchors via ConnectionFactory."""

from __future__ import annotations

import logging

from bot_components.anchors.bookmarks.classify import MAX_ANCHOR_TITLE_LEN
from bot_components.storage import ConnectionFactory, open_connection

logger = logging.getLogger(__name__)

MAX_SNIPPET_LEN = 1000


def _unique_anchor_title(conn, user_id: int, base: str) -> str:
    uid = str(user_id)
    base = (base or "Якорь")[:MAX_ANCHOR_TITLE_LEN]
    title = base
    n = 2
    while True:
        row = conn.execute(
            "SELECT 1 FROM conversation_anchors WHERE user_id=? AND title=? LIMIT 1",
            (uid, title),
        ).fetchone()
        if not row:
            return title
        suffix = f" ({n})"
        title = (base[: MAX_ANCHOR_TITLE_LEN - len(suffix)] + suffix)[:MAX_ANCHOR_TITLE_LEN]
        n += 1
        if n > 500:
            return base[: MAX_ANCHOR_TITLE_LEN - 20] + " (копия)"


def count_anchors(factory: ConnectionFactory, user_id: int) -> int:
    try:
        with open_connection(factory) as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS c FROM conversation_anchors WHERE user_id=?",
                (str(user_id),),
            ).fetchone()
        return int(row["c"]) if row else 0
    except Exception as exc:
        logger.exception("count_anchors: %s", exc)
        return 0


def insert_anchor(
    factory: ConnectionFactory,
    user_id: int,
    title: str,
    context_snippet: str,
    message_ref: int,
    max_anchors: int,
) -> tuple[bool, str]:
    if max_anchors < 1:
        max_anchors = 20
    uid = str(user_id)
    snippet = (context_snippet or "")[:MAX_SNIPPET_LEN]
    try:
        with open_connection(factory) as conn:
            n = int(
                conn.execute(
                    "SELECT COUNT(*) AS c FROM conversation_anchors WHERE user_id=?",
                    (uid,),
                ).fetchone()["c"]
            )
            if n >= max_anchors:
                return (
                    False,
                    "Лимит якорей исчерпан — удали старые («покажи якоря») и попробуй снова.",
                )
            final_title = _unique_anchor_title(conn, user_id, title)
            conn.execute(
                """
                INSERT INTO conversation_anchors (user_id, title, context_snippet, message_ref)
                VALUES (?, ?, ?, ?)
                """,
                (uid, final_title, snippet, message_ref),
            )
            conn.commit()
        return True, final_title
    except Exception as exc:
        logger.exception("insert_anchor: %s", exc)
        return False, "Не удалось сохранить якорь — ошибка базы."


def list_anchor_rows(factory: ConnectionFactory, user_id: int) -> list[dict]:
    try:
        with open_connection(factory) as conn:
            rows = conn.execute(
                """
                SELECT id, title, created_at
                FROM conversation_anchors
                WHERE user_id=?
                ORDER BY id DESC
                """,
                (str(user_id),),
            ).fetchall()
        return [dict(r) for r in rows]
    except Exception as exc:
        logger.exception("list_anchor_rows: %s", exc)
        return []


def get_anchor(factory: ConnectionFactory, user_id: int, anchor_id: int) -> dict | None:
    try:
        with open_connection(factory) as conn:
            row = conn.execute(
                """
                SELECT id, user_id, title, context_snippet, message_ref, created_at
                FROM conversation_anchors
                WHERE id=? AND user_id=?
                """,
                (anchor_id, str(user_id)),
            ).fetchone()
        return dict(row) if row else None
    except Exception as exc:
        logger.exception("get_anchor: %s", exc)
        return None


def delete_anchor_by_id(
    factory: ConnectionFactory, user_id: int, anchor_id: int
) -> tuple[bool, str | None]:
    uid = str(user_id)
    try:
        with open_connection(factory) as conn:
            row = conn.execute(
                "SELECT title FROM conversation_anchors WHERE id=? AND user_id=?",
                (anchor_id, uid),
            ).fetchone()
            if not row:
                return False, None
            title = str(row["title"])
            conn.execute(
                "DELETE FROM conversation_anchors WHERE id=? AND user_id=?",
                (anchor_id, uid),
            )
            conn.commit()
        return True, title
    except Exception as exc:
        logger.exception("delete_anchor_by_id: %s", exc)
        return False, None


def delete_anchor_by_title(
    factory: ConnectionFactory, user_id: int, title: str
) -> tuple[bool, str | None]:
    uid = str(user_id)
    needle = (title or "").strip()
    if not needle:
        return False, None
    try:
        with open_connection(factory) as conn:
            row = conn.execute(
                """
                SELECT id, title FROM conversation_anchors
                WHERE user_id=? AND LOWER(title)=LOWER(?)
                ORDER BY id DESC LIMIT 1
                """,
                (uid, needle),
            ).fetchone()
            if not row:
                return False, None
            tid = int(row["id"])
            removed = str(row["title"])
            conn.execute(
                "DELETE FROM conversation_anchors WHERE id=? AND user_id=?",
                (tid, uid),
            )
            conn.commit()
        return True, removed
    except Exception as exc:
        logger.exception("delete_anchor_by_title: %s", exc)
        return False, None
