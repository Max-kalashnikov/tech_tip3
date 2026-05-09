# Контрольная работа №4

FastAPI-проект для заданий 9.1, 10.1, 10.2, 11.1 и 11.2.

## Что реализовано

- SQLAlchemy-модель `Product` с полями `id`, `title`, `price`, `count`, `description`.
- Alembic-миграции:
  - `20260509_0001_create_products` создает таблицу `products` и добавляет две записи.
  - `20260509_0002_add_product_description` добавляет обязательное поле `description`.
- Пользовательские исключения `CustomExceptionA` и `CustomExceptionB` с единым форматом ответа.
- Пользовательская обработка ошибок валидации `RequestValidationError`.
- Эндпоинты для пользователей с in-memory-хранилищем.
- Асинхронные тесты через `pytest-asyncio`, `httpx.AsyncClient`, `ASGITransport` и `Faker`.

## Установка

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Миграции базы данных

```bash
python -m alembic upgrade head
```

По умолчанию используется SQLite-файл `app.db`. Для другой базы можно задать переменную окружения `DATABASE_URL`.

## Запуск приложения

```bash
python -m uvicorn app.main:app --reload
```

После запуска:

- Swagger UI: `http://127.0.0.1:8000/docs`
- Список продуктов: `GET /products`
- Кастомные ошибки: `GET /custom-error-a`, `GET /custom-error-b/42`
- Валидация пользователя: `POST /validate-user`
- CRUD-сценарии пользователей: `POST /users`, `GET /users/{id}`, `DELETE /users/{id}`

## Тестирование

```bash
python -m pytest
```

Тесты проверяют создание, получение и удаление пользователей, повторное удаление, получение несуществующего пользователя, пользовательские исключения и кастомный формат ошибок валидации.
