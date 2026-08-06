"""Optional thin aiogram 3 helper for concierge_run callback.

Host still implements search (Tavily/etc.) via ``on_run`` coroutine.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from bot_components.concierge.contract import CONCIERGE_CALLBACK
from bot_components.concierge.pending import PendingConciergeStore


def register_concierge_callback(
    router: Any,
    *,
    enabled: bool,
    store: PendingConciergeStore,
    on_run: Callable[[Any, str], Awaitable[None]],
    disabled_text: str = "Консьерж выключен (CONCIERGE_ENABLED=false).",
) -> None:
    """
    Attach a CallbackQuery handler for ``concierge_run`` to an aiogram Router.

    ``on_run(callback, query)`` must perform search + reply.
    """
    try:
        from aiogram import F
        from aiogram.types import CallbackQuery
    except ImportError as exc:  # pragma: no cover
        raise ImportError(
            "aiogram is required for register_concierge_callback; pip install aiogram>=3.7"
        ) from exc

    @router.callback_query(F.data == CONCIERGE_CALLBACK)
    async def _concierge_run(callback: CallbackQuery) -> None:
        await callback.answer()
        if not enabled:
            if callback.message:
                await callback.message.answer(disabled_text)
            return
        uid = int(callback.from_user.id) if callback.from_user else 0
        query = store.pop(uid) or ""
        if not query.strip():
            if callback.message:
                await callback.message.answer(
                    "Не нашёл сохранённый запрос — напиши снова, что нужно найти."
                )
            return
        await on_run(callback, query)
