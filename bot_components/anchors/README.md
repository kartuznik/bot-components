# Anchors (bookmarks + templates)

Один модуль с двумя подпакетами:

| Подпакет | Триггер | Суть |
|----------|---------|------|
| `bookmarks` | «запомни…», `/bookmarks` | Закладка на фрагмент диалога |
| `templates` | «сохрани…», `/templates` | Готовый текст ответа бота |

Хранилище — SQLite через `ConnectionFactory` (без `app.database` хоста).

## Встраивание

```python
from bot_components.storage import make_sqlite_factory
from bot_components.anchors.bookmarks import (
    classify_anchor_command,
    ensure_anchors_schema,
    insert_anchor,
    list_anchor_rows,
)
from bot_components.anchors.templates import (
    classify_save_template_command,
    ensure_templates_schema,
    get_last_assistant_reply,
    insert_template,
)

factory = make_sqlite_factory("bot.db")
ensure_anchors_schema(factory)
ensure_templates_schema(factory)

# --- якорь ---
matched, reason, title = classify_anchor_command(text)
if matched and reason.startswith("create"):
    ok, info = insert_anchor(
        factory, user_id, title or "Якорь",
        context_snippet="...", message_ref=0, max_anchors=25,
    )

# --- шаблон ---
ok_save, why = classify_save_template_command(text)
if ok_save:
    class Mem:
        def get_last_assistant_reply(self, uid: int) -> str | None:
            return "... last bot reply ..."
    body = get_last_assistant_reply(Mem(), user_id)
    insert_template(factory, user_id, "Без названия", body or "", max_per_user=30)
```

Рекомендуемый флаг хоста: `ANCHORS_ENABLED` (библиотека его не читает — хост гейтит хендлеры).

### Сниппет якоря из истории

Реализуйте `ConversationHistoryProvider` (`last_assistant` / `messages_before`) и вызовите `build_anchor_snippet_and_ref(...)`.

### Keyboards

`build_anchors_list_keyboard` / `build_templates_list_keyboard` требуют `aiogram`.

## Схема

- `conversation_anchors(user_id, title, context_snippet, message_ref, created_at)`
- `user_templates(user_id, title, content, created_at)`

Совместимы с таблицами Кузи по именам колонок; миграции существующих инстансов — зона ответственности хоста.

## Не входит

Автоудаление, облачный sync, цитирование веб-источников, FSM редактора постов.
