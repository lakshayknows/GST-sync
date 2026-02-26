# GST Sync Backend

A production-grade FastAPI backend service implementing a GST (Goods & Services Tax) data sync system with JWT authentication, Role-Based Access Control (RBAC), retry logic, structured logging, and layered architecture.

---

## Features

- **JWT Authentication** — Secure registration & login with bcrypt password hashing
- **Role-Based Access Control** — Admin and User roles enforced via FastAPI dependency injection
- **GST Sync Endpoint** — Async external API integration with automatic retry & timeout handling
- **Failure Resilience** — Exponential backoff retry logic, 20% simulated failure rate for testing
- **Structured Logging** — JSON-formatted logs with timestamp, user ID, and operation status
- **Layered Architecture** — Routes → Controllers → Services → Models separation
- **OpenAPI Documentation** — Auto-generated Swagger UI and ReDoc

---

## Tech Stack

| Layer          | Technology               |
|----------------|--------------------------|
| Framework      | FastAPI                  |
| Server         | Uvicorn                  |
| ORM            | SQLAlchemy               |
| Database       | SQLite (dev) / PostgreSQL (prod) |
| Auth           | python-jose (JWT) + passlib (bcrypt) |
| HTTP Client    | httpx (async)            |
| Config         | pydantic-settings        |

---

## Project Structure

```
src/
├── main.py                    # Application entry point
├── config/
│   ├── settings.py            # Environment configuration (pydantic-settings)
│   └── database.py            # SQLAlchemy engine, session, dependency
├── models/
│   ├── user_model.py          # User table schema
│   └── gst_model.py           # GST data table schema
├── services/
│   ├── auth_service.py        # Password hashing, JWT, user CRUD
│   └── gst_service.py         # External API calls, retry, sync logic
├── controllers/
│   ├── auth_controller.py     # Registration & login flow
│   └── gst_controller.py      # Sync & record retrieval flow
├── routes/
│   ├── auth_routes.py         # POST /auth/register, POST /auth/login
│   └── gst_routes.py          # POST /sync-gst, GET /gst-records
├── middleware/
│   ├── auth_middleware.py     # JWT extraction & validation dependency
│   ├── rbac_middleware.py     # Role-check dependency (require_role)
│   └── error_handler.py      # Global exception handlers
└── utils/
    ├── logger.py              # Structured logging utility
    └── retry.py               # Async retry decorator with backoff
```

---

## Quick Start

### 1. Clone & Setup

```bash
git clone https://github.com/lakshayknows/GST-sync.git
cd GST-sync
```

### 2. Create Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
copy .env.example .env
# Edit .env and set a strong JWT_SECRET for production
```

### 5. Run the Server

```bash
uvicorn src.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`

---

## API Endpoints

| Method | Endpoint                    | Auth     | Role   | Description              |
|--------|-----------------------------|----------|--------|--------------------------|
| GET    | `/health`                   | —        | —      | Health check             |
| POST   | `/api/v1/auth/register`     | —        | —      | Register a new user      |
| POST   | `/api/v1/auth/login`        | —        | —      | Login & get JWT token    |
| POST   | `/api/v1/sync-gst`          | Bearer   | admin  | Trigger GST data sync    |
| GET    | `/api/v1/gst-records`       | Bearer   | any    | Get all synced records   |

---

## API Documentation

- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

---

## Usage

### Register an Admin

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@example.com", "password": "<YOUR_STRONG_PASSWORD>", "role": "admin"}'
```

### Login

```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@example.com", "password": "<YOUR_STRONG_PASSWORD>"}'
```

### Trigger GST Sync (Admin Only)

```bash
curl -X POST http://127.0.0.1:8000/api/v1/sync-gst \
  -H "Authorization: Bearer <your-jwt-token>"
```

### Get GST Records

```bash
curl http://127.0.0.1:8000/api/v1/gst-records \
  -H "Authorization: Bearer <your-jwt-token>"
```

---

## Environment Variables

| Variable               | Description                     | Default                  |
|------------------------|---------------------------------|--------------------------|
| `JWT_SECRET`           | Secret key for JWT signing      | *(required)*             |
| `JWT_ALGORITHM`        | JWT algorithm                   | `HS256`                  |
| `JWT_EXPIRATION_MINUTES` | Token expiry in minutes       | `30`                     |
| `DATABASE_URL`         | Database connection string      | `sqlite:///./gst_sync.db`|
| `API_TIMEOUT`          | External API timeout (seconds)  | `10`                     |
| `API_MAX_RETRIES`      | Max retry attempts              | `3`                      |
| `API_RETRY_DELAY`      | Initial retry delay (seconds)   | `1.0`                    |
| `APP_NAME`             | Application name                | `GST-Sync-Backend`       |
| `APP_ENV`              | Environment                     | `development`            |
| `DEBUG`                | Debug mode                      | `false`                  |

---

## AI Usage Transparency

This project was developed with assistance from an AI coding assistant (Google Gemini / Antigravity). The AI was used for:

- **Code generation** — Initial scaffolding of the layered architecture, models, services, middleware, controllers, and routes
- **Architecture design** — Structuring the project according to the specification files (routes → controllers → services → models separation)
- **Best practices implementation** — JWT auth with bcrypt, RBAC via dependency injection, structured logging, retry with exponential backoff
- **Documentation** — README generation and inline code documentation

All generated code was reviewed, tested, and validated against the project specification requirements. The AI did **not** make autonomous decisions about business logic — all behavior (20% failure simulation, retry counts, JWT payload structure, RBAC roles) was explicitly defined in the specification files and implemented accordingly.

**Tools used:** Google Gemini (Antigravity), Python 3.10+, FastAPI, SQLAlchemy, python-jose, passlib, httpx

---

## License

Apache-2.0