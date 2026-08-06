"""Storage protocols — no hard dependency on a host bot's database module."""

from __future__ import annotations

import sqlite3
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Protocol


class ConnectionFactory(Protocol):
    """Callable that yields an open sqlite3 connection (row_factory recommended)."""

    def __call__(self) -> sqlite3.Connection: ...


@contextmanager
def open_connection(factory: ConnectionFactory) -> Iterator[sqlite3.Connection]:
    """Open and close a connection from a factory (commit left to caller)."""
    conn = factory()
    try:
        if conn.row_factory is None:
            conn.row_factory = sqlite3.Row
        yield conn
    finally:
        conn.close()


def make_sqlite_factory(path: str) -> Callable[[], sqlite3.Connection]:
    """Helper: tempfile or file path → ConnectionFactory."""

    def _factory() -> sqlite3.Connection:
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row
        return conn

    return _factory
