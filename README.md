# Star Wars API — Asyncio

Асинхронная загрузка данных о 82 персонажах Star Wars в PostgreSQL.

## Стек технологий

- Python 3.13
- asyncio
- aiohttp
- SQLAlchemy
- asyncpg
- PostgreSQL
- Docker Compose

## Источник данных

Используется https://swapi.dev/api/ вместо указанного в задании swapi-node.vercel.app в связи с проблемами доступности исходного API.

## Запуск проекта

1. Создать виртуальное окружение и установить зависимости:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Создать файл `.env` на основе `.env.example` и указать собственный пароль.

3. Запустить PostgreSQL:

```bash
docker compose up -d
```

4. Создать таблицу:

```bash
python migrate.py
```

5. Загрузить данные:

```bash
python load_data.py
```

## Проверка результата

```bash
docker compose exec db psql -U starwars -d starwars -c "SELECT COUNT(*) FROM people;"
```

Ожидаемый результат: 82 записи.

## Остановка контейнера

```bash
docker compose down
```
