# bot-components

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![aiogram 3.x](https://img.shields.io/badge/aiogram-3.x-optional-green.svg)](https://docs.aiogram.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Переиспользуемые компоненты для Telegram-ботов на aiogram 3: консьерж (intent) и якоря (закладки + шаблоны).**

| Паспорт | |
|---|---|
| **Уровень** | Level 1 (библиотека модулей, без оркестрации LLM) |
| **Статус** | `active` (первая публикация; без обязательной привязки к конкретному продукту) |
| **Ценность** | Вынести общие UX-слои из продуктов в одну библиотеку вместо копипасты |

## О проекте

Библиотека `kartuznik/bot-components` — общий слой для AI/Telegram-ботов: распознавание «консьерж»-намерений и сохранение контекста (якоря / шаблоны ответов).

### Что умеет

- **Concierge** — классификация intent, pending-store, env-флаг, контракт кнопки `concierge_run`, опциональный тонкий callback-router (без Tavily/OpenAI)
- **Anchors** — подпакеты `bookmarks` («запомни») и `templates` («сохрани»), CRUD на SQLite через протокол `ConnectionFactory`
- Документация по встраиванию в произвольный aiogram-бот + unit-тесты

### Чего не умеет (честный scope)

- Не полноценный бот и не LLM-агент
- Не веб-поиск и не вызовы внешних API (поиск делает хост)
- Не мигратор существующих БД продуктов и не drop-in замена модулей Кузи без отдельного этапа wiring
- Не multi-tenant SaaS / биллинг / мониторинг

## Быстрый старт

```bash
git clone https://github.com/kartuznik/bot-components.git
cd bot-components
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

Установка в продукт:

```bash
pip install "git+https://github.com/kartuznik/bot-components.git"
# или: pip install -e /path/to/bot-components
```

Опционально для keyboards/router: `pip install -e ".[aiogram]"`.

## Архитектура

```mermaid
flowchart LR
  HostBot[Host aiogram bot] --> Concierge[bot_components.concierge]
  HostBot --> Anchors[bot_components.anchors]
  Concierge --> Intent[intent + pending + flag]
  Anchors --> BM[bookmarks]
  Anchors --> TP[templates]
  BM --> SQLite[(SQLite via ConnectionFactory)]
  TP --> SQLite
  Concierge -.->|search owned by host| Tavily[Tavily / other]
```

## Компоненты

| Модуль | Описание | README |
|--------|----------|--------|
| `bot_components.concierge` | Intent + pending + `CONCIERGE_ENABLED` | [bot_components/concierge/README.md](bot_components/concierge/README.md) |
| `bot_components.anchors` | Якоря + шаблоны | [bot_components/anchors/README.md](bot_components/anchors/README.md) |

## Переменные окружения (имена)

| Имя | Назначение |
|-----|------------|
| `CONCIERGE_ENABLED` | Вкл/выкл консьерж-слой на стороне хоста (хелпер `is_concierge_enabled`) |
| `ANCHORS_ENABLED` | Рекомендуемый флаг хоста для якорей/шаблонов (библиотека сама env не читает) |

Секреты в репозиторий не кладутся.

## Self-heal / деградация

Библиотека не ходит во внешние API. При ошибках SQLite CRUD возвращает `(False, сообщение)` / пустые списки и пишет в лог — хост решает, что показать пользователю. Без aiogram keyboards/router недоступны (ядро classify/CRUD работает без aiogram).

## Демо

Плейсхолдеры (добавить позже):

- `docs/demo/concierge-button.png` — кнопка `concierge_run`
- `docs/demo/bookmarks-list.png` — список якорей
- `docs/demo/templates-save.png` — сохранение шаблона

## FAQ

1. **Нужен ли aiogram?** Для classify/CRUD/pending — нет. Для inline-keyboards и `register_concierge_callback` — да (`[aiogram]`).
2. **Совместимо ли с Кузей?** Извлечено из паттернов Кузи; runtime Кузи на этапе публикации **не** переведён на пакет (отдельный этап).
3. **Где схема таблиц?** `ensure_anchors_schema` / `ensure_templates_schema` создают совместимые таблицы.
4. **Кто делает поиск?** Только хост-бот после `concierge_run`.
5. **«запомни» vs «сохрани»?** `запомни` → bookmarks; `сохрани` → templates.

## Актуализация

Обновлено: 2026-08-06. Changelog — история git.

## Лицензирование и коммерческое использование

Базовая лицензия репозитория — **MIT** (файл [LICENSE](LICENSE)): код можно изучать, форкать и использовать self-hosted.

Коммерческие условия и редакции доступны **по запросу через контакт**. Редакции описываются **по составу возможностей**, без денежных цифр в git. Конкретные цены и коммерческие условия живут **вне** продуктового git.

| Редакция | Состав (ориентир) |
|----------|-------------------|
| **Community (MIT)** | Библиотека as-is, self-host, unit-тесты |
| **Starter** | Community + помощь во встраивании в один бот |
| **Team** | Несколько продуктов, согласованные контракты callback/schema |
| **Custom** | Индивидуальный scope (другие стораджи, i18n, FSM) |

## License

См. [LICENSE](LICENSE) (MIT, English canonical text).
