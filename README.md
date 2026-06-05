# Smart Lamps AI Consultant (тестовый MVP)

Веб-чат с AI-консультантом для подбора уличных LED-прожекторов Smart Lamps (DeepSeek).

**Статус:** ✅ MVP реализован  
**Документация:** [docs/STATUS.md](docs/STATUS.md) · [docs/PRD.md](docs/PRD.md) · [docs/TASKS.md](docs/TASKS.md)

---

## Что сделано

- **Backend:** FastAPI + DeepSeek + каталог из JSON
- **Frontend:** одностраничный чат с карточками товаров (фото, цена, наличие)
- **Данные:** 14 SKU из CommerceML, розничные цены, суммарные остатки
- **Сценарий:** приветствие → 2–4 вопроса → презентация → Q&A
- **Ограничения по PRD:** без заказов, контактов, аналитики, брендинга

---

## Быстрый старт

```bash
# 1. Установить зависимости
pip install -r requirements.txt

# 2. Настроить API-ключ
cp .env.example .env
# Вписать DEEPSEEK_API_KEY в .env

# 3. (Опционально) Обновить каталог из XML
python scripts/analyze_webdata.py

# 4. Запустить сервер
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Откройте в браузере: http://localhost:8000

---

## Структура проекта

```
TestBot/
├── backend/
│   ├── main.py       # FastAPI, маршруты
│   ├── catalog.py    # загрузка каталога
│   ├── chat.py       # сессии диалога
│   ├── llm.py        # DeepSeek API
│   ├── prompt.py     # system prompt
│   └── config.py     # конфигурация
├── frontend/
│   ├── index.html    # страница чата
│   ├── style.css
│   └── app.js
├── webdata/webdata/  # XML-выгрузка + import_files/
├── docs/             # PRD, STATUS, база знаний, catalog JSON
└── scripts/
    ├── analyze_webdata.py  # парсер CommerceML
    └── test_chat.py        # E2E-тест
```

---

## API

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/` | Страница чата |
| POST | `/api/chat/start` | Приветствие, `{ session_id, reply, products }` |
| POST | `/api/chat` | Сообщение → `{ session_id, reply, products }` |
| GET | `/api/catalog` | Каталог (отладка) |
| GET | `/api/health` | Health check |
| GET | `/images/...` | Фотографии товаров |

---

## Обновление каталога

1. Заменить файлы в `webdata/webdata/`
2. Запустить `python scripts/analyze_webdata.py`
3. Перезапустить сервер

---

## Тестирование

```bash
python scripts/test_chat.py
```

Пример результата — в `scripts/test_out.txt`.

---

## Не реализовано

- Деплой на прод-сервер
- Оформление заказа, контакты менеджера
- Аналитика диалогов

См. полный список в [docs/STATUS.md](docs/STATUS.md).
