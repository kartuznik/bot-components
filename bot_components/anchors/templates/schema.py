"""DDL for user_templates."""

from __future__ import annotations

from bot_components.storage import ConnectionFactory, open_connection

TABLE_SQL = """
CREATE TABLE IF NOT EXISTS user_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""

INDEX_SQL = "CREATE INDEX IF NOT EXISTS idx_user_templates_user_id ON user_templates(user_id)"


def ensure_templates_schema(factory: ConnectionFactory) -> None:
    with open_connection(factory) as conn:
        conn.execute(TABLE_SQL)
        conn.execute(INDEX_SQL)
        conn.commit()
