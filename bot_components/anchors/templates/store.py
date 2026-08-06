"""CRUD for user_templates via ConnectionFactory."""

from __future__ import annotations

import logging

from bot_components.anchors.templates.classify import MAX_TITLE_LEN
from bot_components.storage import ConnectionFactory, open_connection

logger = logging.getLogger(__name__)

MAX_CONTENT_STORE = 120_000


def _unique_title(conn, user_id: int, base: str) -> str:
    uid = str(user_id)
    base = (base or "Без названия")[:MAX_TITLE_LEN]
    title = base
    n = 2
    while True:
        row = conn.execute(
            "SELECT 1 FROM user_templates WHERE user_id=? AND title=? LIMIT 1",
            (uid, title),
        ).fetchone()
        if not row:
            return title
        suffix = f" ({n})"
        title = (base[: MAX_TITLE_LEN - len(suffix)] + suffix)[:MAX_TITLE_LEN]
        n += 1
        if n > 500:
            return base[: MAX_TITLE_LEN - 20] + " (копия)"


def list_template_rows(factory: ConnectionFactory, user_id: int) -> list[dict]:
    try:
        with open_connection(factory) as conn:
            rows = conn.execute(
                """
                SELECT id, title, created_at
                FROM user_templates
                WHERE user_id=?
                ORDER BY id DESC
                """,
                (str(user_id),),
            ).fetchall()
        return [dict(r) for r in rows]
    except Exception as exc:
        logger.exception("list_template_rows: %s", exc)
        return []


def get_template(factory: ConnectionFactory, user_id: int, template_id: int) -> dict | None:
    try:
        with open_connection(factory) as conn:
            row = conn.execute(
                """
                SELECT id, user_id, title, content, created_at
                FROM user_templates
                WHERE id=? AND user_id=?
                """,
                (template_id, str(user_id)),
            ).fetchone()
        return dict(row) if row else None
    except Exception as exc:
        logger.exception("get_template: %s", exc)
        return None


def insert_template(
    factory: ConnectionFactory,
    user_id: int,
    title: str,
    content: str,
    max_per_user: int,
) -> tuple[bool, str]:
    uid = str(user_id)
    body = (content or "").strip()
    if not body:
        return False, "Нечего сохранять — нет текста ответа бота."
    if len(body) > MAX_CONTENT_STORE:
        body = body[:MAX_CONTENT_STORE] + "\n… (текст обрезан по длине)"
    try:
        with open_connection(factory) as conn:
            cnt = conn.execute(
                "SELECT COUNT(*) AS c FROM user_templates WHERE user_id=?",
                (uid,),
            ).fetchone()
            if int(cnt["c"]) >= max_per_user:
                return (
                    False,
                    f"Лимит шаблонов ({max_per_user}) исчерпан — удали лишние.",
                )
            final_title = _unique_title(conn, user_id, title)
            conn.execute(
                """
                INSERT INTO user_templates (user_id, title, content)
                VALUES (?, ?, ?)
                """,
                (uid, final_title, body),
            )
            conn.commit()
        return True, final_title
    except Exception as exc:
        logger.exception("insert_template: %s", exc)
        return False, "Не удалось сохранить шаблон — ошибка базы."


def delete_template_by_id(
    factory: ConnectionFactory, user_id: int, template_id: int
) -> tuple[bool, str | None]:
    uid = str(user_id)
    try:
        with open_connection(factory) as conn:
            row = conn.execute(
                "SELECT title FROM user_templates WHERE id=? AND user_id=?",
                (template_id, uid),
            ).fetchone()
            if not row:
                return False, None
            title = str(row["title"])
            conn.execute(
                "DELETE FROM user_templates WHERE id=? AND user_id=?",
                (template_id, uid),
            )
            conn.commit()
        return True, title
    except Exception as exc:
        logger.exception("delete_template_by_id: %s", exc)
        return False, None


def delete_template_by_title(
    factory: ConnectionFactory, user_id: int, title_query: str
) -> tuple[bool, str | None]:
    uid = str(user_id)
    q = (title_query or "").strip()
    if not q:
        return False, None
    try:
        with open_connection(factory) as conn:
            row = conn.execute(
                """
                SELECT id, title FROM user_templates
                WHERE user_id=? AND lower(title)=lower(?)
                ORDER BY id DESC
                LIMIT 1
                """,
                (uid, q),
            ).fetchone()
            if not row:
                return False, None
            tid = int(row["id"])
            title = str(row["title"])
            conn.execute(
                "DELETE FROM user_templates WHERE id=? AND user_id=?",
                (tid, uid),
            )
            conn.commit()
        return True, title
    except Exception as exc:
        logger.exception("delete_template_by_title: %s", exc)
        return False, None
