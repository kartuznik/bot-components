# Concierge

Распознавание «помощнического» намерения и контракт кнопки подтверждения поиска. **Без** Tavily/OpenAI.

## Возможности

- `concierge_intent(text)` — эвристики POS/NEG
- `PendingConciergeStore` — in-memory pending query
- `apply_concierge_layer(...)` — нормализация кнопок + `concierge_run`
- `is_concierge_enabled()` / `parse_bool_env` — флаг `CONCIERGE_ENABLED`
- `CONCIERGE_PROMPT_HINT` — фрагмент для system prompt
- `register_concierge_callback` — опциональный aiogram Router helper

## Встраивание в aiogram-бот

```python
import os
from aiogram import Router
from bot_components.concierge import (
    CONCIERGE_CALLBACK,
    CONCIERGE_PROMPT_HINT,
    PendingConciergeStore,
    apply_concierge_layer,
    is_concierge_enabled,
)
from bot_components.concierge.router import register_concierge_callback

enabled = is_concierge_enabled()  # CONCIERGE_ENABLED
store = PendingConciergeStore()
router = Router()

# 1) После ответа LLM:
buttons, is_generic = apply_concierge_layer(
    user_id, user_text, model_buttons,
    enabled=enabled, store=store, is_generic=False,
)
# отправить answer + inline buttons хостом

# 2) Callback → ваш поиск:
async def on_run(callback, query: str) -> None:
    results = await my_tavily_search(query)  # хост!
    await callback.message.answer(results)

register_concierge_callback(
    router, enabled=enabled, store=store, on_run=on_run,
)
```

Добавьте `CONCIERGE_PROMPT_HINT` в system prompt, если модель сама должна предлагать кнопку.

## Env

| Имя | По умолчанию | Смысл |
|-----|--------------|--------|
| `CONCIERGE_ENABLED` | `true` (если не задано) | Выключить слой без удаления кода |

## Не входит

Поиск, ранжирование, цитирование источников, биллинг.
