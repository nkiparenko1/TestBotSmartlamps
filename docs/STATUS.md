# Статус реализации: AI-консультант Smart Lamps

**Дата:** 2026-06-05  
**Версия MVP:** 0.1  
**Статус:** ✅ Реализован и протестирован локально

---

## Краткое описание

Тестовый веб-сайт с чатом. AI-консультант на **DeepSeek** помогает B2C-покупателям подобрать уличный LED-прожектор из 14 SKU (STR-FIRE ECO / PRO / REF). Бот задаёт 2–4 вопроса, делает персонализированную презентацию с ценой и наличием, показывает фото. Только консультация — без заказов и контактов.

---

## Что реализовано

### Инфраструктура
| Компонент | Файл | Статус |
|-----------|------|--------|
| Зависимости Python | `requirements.txt` | ✅ |
| Конфигурация (.env) | `.env.example`, `.gitignore` | ✅ |
| Документация запуска | `README.md` | ✅ |

### Данные и каталог
| Компонент | Файл | Статус |
|-----------|------|--------|
| Парсер CommerceML | `scripts/analyze_webdata.py` | ✅ |
| JSON-каталог (14 SKU) | `docs/catalog_parsed.json` | ✅ |
| Catalog Service | `backend/catalog.py` | ✅ |
| Серия ECO/PRO/REF, `in_stock`, `image_urls` | в `catalog.py` при загрузке | ✅ |
| Раздача фото | `GET /images/...` | ✅ |

### Backend (FastAPI)
| Компонент | Файл | Статус |
|-----------|------|--------|
| Точка входа | `backend/main.py` | ✅ |
| Конфиг | `backend/config.py` | ✅ |
| System prompt + приветствие | `backend/prompt.py` | ✅ |
| Клиент DeepSeek API | `backend/llm.py` | ✅ |
| Сессии диалога (in-memory) | `backend/chat.py` | ✅ |
| `POST /api/chat/start` | приветствие | ✅ |
| `POST /api/chat` | диалог | ✅ |
| `GET /api/catalog` | отладка | ✅ |
| `GET /api/health` | health check | ✅ |

### Frontend
| Компонент | Файл | Статус |
|-----------|------|--------|
| Страница чата | `frontend/index.html` | ✅ |
| Стили (нейтральный UI) | `frontend/style.css` | ✅ |
| Логика чата | `frontend/app.js` | ✅ |
| Карточки товаров с фото | в `app.js` | ✅ |
| Индикатор «печатает…» | в `app.js` | ✅ |
| Сессия в localStorage | в `app.js` | ✅ |

### AI и промпт
| Требование | Статус |
|------------|--------|
| DeepSeek `deepseek-chat` | ✅ |
| System prompt из `AI_AGENT_KNOWLEDGE.md` + каталог | ✅ |
| B2C-тон, простой язык | ✅ |
| 2–4 уточняющих вопроса | ✅ (проверено) |
| Персонализированная презентация | ✅ |
| Запрет контактов и заказов | ✅ в промпте |
| Розничные цены и суммарный остаток | ✅ |

### Тестирование
| Компонент | Файл | Статус |
|-----------|------|--------|
| Скрипт E2E-теста | `scripts/test_chat.py` | ✅ |
| Пример диалога | `scripts/test_out.txt` | ✅ |

**Проверенный сценарий:** двор 50 м² → широкий свет → бюджет 5000 ₽ → рекомендация ECO 50W (2 500 ₽) и ECO 100W (4 200 ₽) с корректными SKU и карточками.

---

## Архитектура (как реализовано)

```
Браузер (frontend/)
    │  POST /api/chat/start, /api/chat
    ▼
FastAPI (backend/main.py)
    ├── ChatService (backend/chat.py) — сессии in-memory
    ├── CatalogService (backend/catalog.py) — catalog_parsed.json
    ├── build_system_prompt (backend/prompt.py) — AI_AGENT_KNOWLEDGE.md
    └── chat_completion (backend/llm.py) — DeepSeek API
    │
    ├── StaticFiles /images → webdata/webdata/
    └── StaticFiles /static → frontend/
```

**Стек:** Python 3.13, FastAPI, httpx, DeepSeek API, HTML/CSS/vanilla JS.

---

## Критерии приёмки MVP (PRD §16)

| # | Критерий | Статус |
|---|----------|--------|
| 1 | Веб-сайт с чатом и приветствием | ✅ |
| 2 | 2–4 уточняющих вопроса (B2C) | ✅ |
| 3 | Презентация с ≥1 SKU | ✅ |
| 4 | Цена и остаток из `catalog_parsed.json` | ✅ |
| 5 | Фото товара в чате | ✅ |
| 6 | Свободный Q&A после презентации | ✅ |
| 7 | Нет кнопок заказа и контактов | ✅ |
| 8 | Нет аналитики | ✅ |
| 9 | Отказ при несуществующем товаре | ✅ (через промпт) |

---

## Не реализовано (по PRD — out of scope или v2)

| Функция | Причина |
|---------|---------|
| Оформление заказа | Out of scope |
| Контакты менеджера | Out of scope |
| Аналитика диалогов | Out of scope |
| Брендинг Smart Lamps | Не требовался |
| Деплой на VPS | Опционально (задача 7.2) |
| Автообновление из 1С | Out of scope |
| Персистентные сессии (БД) | Не требовалось для MVP |
| Стриминг ответов DeepSeek | Не требовалось |
| Задача 4.2 как отдельный UI | API есть, UI нет |
| Доработка парсера (series в JSON) | Серия вычисляется в runtime в `catalog.py` |

---

## Запуск

```bash
pip install -r requirements.txt
# DEEPSEEK_API_KEY в .env
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

→ http://localhost:8000

---

## Связанные документы

| Документ | Назначение |
|----------|------------|
| [PRD.md](PRD.md) | Требования (обновлены под реализацию) |
| [TASKS.md](TASKS.md) | План задач (отмечены выполненные) |
| [AI_AGENT_KNOWLEDGE.md](AI_AGENT_KNOWLEDGE.md) | База знаний для LLM |
| [../README.md](../README.md) | Быстрый старт |
