"""DDL for conversation_anchors."""

from __future__ import annotations

from bot_components.storage import ConnectionFactory, open_connection

TABLE_SQL = """
CREATE TABLE IF NOT EXISTS conversation_anchors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    title TEXT NOT NULL,
    context_snippet TEXT NOT NULL,
    message_ref INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""

INDEX_SQL = (
    "CREATE INDEX IF NOT EXISTS idx_conversation_anchors_user_id "
    "ON conversation_anchors(user_id)"
)


def ensure_anchors_schema(factory: ConnectionFactory) -> None:
    with open_connection(factory) as conn:
        conn.execute(TABLE_SQL)
        conn.execute(INDEX_SQL)
        conn.commit()
