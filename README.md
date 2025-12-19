# URL Shortener & Todo API

Комбинированный сервис, предоставляющий API для сокращения URL и управления задачами (Todo), построенный на FastAPI и Uvicorn.

[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Uvicorn](https://img.shields.io/badge/Uvicorn-499848?logo=uvicorn&logoColor=white)](https://www.uvicorn.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-1.4.0+-blue)](https://www.sqlalchemy.org/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)

## Содержание
- [Возможности](#возможности)
- [Запуск локально](#запуск-локально)
- [Запуск в Docker](#запуск-в-docker)
- [API Документация](#api-документация)
- [Структура проекта](#структура-проекта)

## Возможности

### URL Shortener
- Создание коротких, запоминающихся URL-адресов
- Перенаправление на оригинальные URL
- Отслеживание статистики переходов
- RESTful API с документацией OpenAPI

### Todo Service
- Полный CRUD для управления задачами
- Отметка задач как выполненных
- Пагинация и фильтрация списка задач
- Валидация входных данных

## Запуск локально

### Требования
- Python 3.8 или новее
- pip (менеджер пакетов Python)

### Установка

1. Клонируйте репозиторий:
   ```bash
   git clone <repository-url>
   cd Solovyev_url_short
   ```

2. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```

### Запуск URL Shortener

1. Инициализация базы данных:
   ```bash
   python -c "from shorturl_app.models import init_db; init_db()"
   ```

2. Запуск сервера:
   ```bash
   cd shorturl_app
   uvicorn main:app --reload --port 8000
   ```

3. Документация API будет доступна по адресу:
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Запуск Todo Service

1. Инициализация базы данных:
   ```bash
   python -c "from todo_app.models import init_db; init_db()"
   ```

2. Запуск сервера:
   ```bash
   cd todo_app
   uvicorn main:app --reload --port 8001
   ```

3. Документация API будет доступна по адресу:
   - Swagger UI: http://localhost:8001/docs
   - ReDoc: http://localhost:8001/redoc

## Запуск в Docker

### Требования
- Установленный Docker

### Запуск отдельных контейнеров

#### URL Shortener
```bash
# Сборка образа
docker build -t shorturl_app ./shorturl_app

# Запуск контейнера
docker run -d -p 8000:80 -v shorturl_data:/app/data --name shorturl_service shorturl_app
```

#### Todo Service
```bash
# Сборка образа
docker build -t todo_app ./todo_app

# Запуск контейнера
docker run -d -p 8001:80 -v todo_data:/app/data --name todo_service todo_app
```

## API Документация

После запуска сервисов документация будет доступна по адресам:

### URL Shortener
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Todo Service
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

## Структура проекта

```
.
├── shorturl_app/         # URL Shortener сервис
│   ├── Dockerfile        # Конфигурация Docker
│   ├── requirements.txt  # Зависимости Python
│   ├── __init__.py
│   ├── main.py           # API эндпоинты
│   └── models.py         # Модели базы данных
├── todo_app/             # Todo сервис
│   ├── Dockerfile        # Конфигурация Docker
│   ├── requirements.txt  # Зависимости Python
│   ├── __init__.py
│   ├── main.py           # API эндпоинты
│   └── models.py         # Модели базы данных
└── README.md             # Документация
```

## Переменные окружения

Оба сервиса поддерживают следующие переменные окружения:

- `DATABASE_URL` - URL для подключения к базе данных (по умолчанию SQLite)
- `SECRET_KEY` - Секретный ключ для подписи JWT токенов
- `ALGORITHM` - Алгоритм шифрования (по умолчанию: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES` - Время жизни токена в минутах (по умолчанию: 30)

