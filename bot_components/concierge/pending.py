"""In-memory pending query store for concierge_run callbacks."""

from __future__ import annotations


class PendingConciergeStore:
    """Maps user_id → last query text (truncated) awaiting web search confirmation."""

    def __init__(self, *, max_len: int = 500) -> None:
        self._pending: dict[int, str] = {}
        self._max_len = max(50, int(max_len))

    def set(self, user_id: int, query: str) -> None:
        self._pending[int(user_id)] = (query or "").strip()[: self._max_len]

    def get(self, user_id: int) -> str | None:
        return self._pending.get(int(user_id))

    def pop(self, user_id: int) -> str | None:
        return self._pending.pop(int(user_id), None)

    def clear(self, user_id: int) -> None:
        self._pending.pop(int(user_id), None)

    def __len__(self) -> int:
        return len(self._pending)
