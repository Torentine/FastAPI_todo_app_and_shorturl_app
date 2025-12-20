# FastAPI Todo App and URL Shortener

A combined service providing URL shortening and Todo management functionality, built with FastAPI and Uvicorn.

[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Uvicorn](https://img.shields.io/badge/Uvicorn-499848?logo=uvicorn&logoColor=white)](https://www.uvicorn.org/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-1.4.0+-blue)](https://www.sqlalchemy.org/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)


## Features

### URL Shortener
- Create short, memorable URLs
- Redirect to original URLs
- Track URL visit statistics
- RESTful API with OpenAPI documentation

### Todo Service
- Full CRUD operations for tasks
- Mark tasks as complete
- Task filtering and pagination
- Input data validation

## Requirements
- Python 3.8+
- pip (Python package manager)

## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd FastAPI_todo_app_and_shorturl_app
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv myenv
   .\myenv\Scripts\Activate
   ```


## Running the Services **LOCAL**

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### URL Shortener

1. Initialize the database:
   ```bash
   python -c "from shorturl_app.models import init_db; init_db()"
   ```

2. Start the server:
   ```bash
   cd shorturl_app
   uvicorn main:app --reload --port 8000
   ```

3. Access the API documentation:
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Todo Service

1. Initialize the database:
   ```bash
   python -c "from todo_app.models import init_db; init_db()"
   ```

2. Start the server:
   ```bash
   cd todo_app
   uvicorn main:app --reload --port 8001
   ```

3. Access the API documentation:
   - Swagger UI: http://localhost:8001/docs
   - ReDoc: http://localhost:8001/redoc

## **Running in Docker**

### Requirements
- Docker installed

### Running from Docker Hub

#### Todo Service
```bash
docker run -d -p 8001:80 --name todo_service -w /app ttiimmiiuuss/todo-service:latest uvicorn todo_app.main:app --host 0.0.0.0 --port 80
```

#### URL Shortener Service
```bash
docker run -d -p 8000:80 --name shorturl_service -w /app ttiimmiiuuss/shorturl-service:latest uvicorn shorturl_app.main:app --host 0.0.0.0 --port 80
```

### Building and Running from Source

#### URL Shortener
```bash
# Build the image
docker build -t shorturl_app ./shorturl_app

# Run the container
docker run -d -p 8000:80 -v shorturl_data:/app/data --name shorturl_service shorturl_app
```

#### Todo Service
```bash
# Build the image
docker build -t todo_app ./todo_app

# Run the container
docker run -d -p 8001:80 -v todo_data:/app/data --name todo_service todo_app
```

## API Documentation

After running the services, the API documentation will be available at:

### URL Shortener
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Todo Service
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

## Project Structure

```
.
├── shorturl_app/         # URL Shortener service
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── __init__.py
│   ├── main.py
│   └── models.py
├── todo_app/             # Todo service
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── __init__.py
│   ├── main.py
│   └── models.py
├── requirements.txt      # Main requirements
└── README.md
```

