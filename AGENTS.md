# AGENTS.md

## Project Overview
QA automation showcase pairing a FastAPI System Under Test (`sut/`) with a Python API/UI test framework (`framework/` and `tests/`).

## Repository Map
- `sut/` — FastAPI + SQLAlchemy + SQLite SUT (`sut/main.py`, routers under `sut/routers/`, schemas in `sut/schemas.py`, DB seeding in `sut/seed.py`, static SPA in `sut/static/`).
- `framework/` — Test client and configuration (`framework/config.py` using `pydantic-settings`, `framework/client_api.py` using `httpx.Client`).
- `tests/api/` — `pytest` API test suites (e.g., `tests/api/test_products.py`).
- `pyproject.toml` — Configures `pytest` with `pythonpath = ["."]`.

## Running the SUT & Tests
- **Start SUT locally:** `.venv/bin/uvicorn sut.main:app --reload` (defaults to `http://localhost:8000`, SQLite DB at `./sut.db`).
- **Run API tests:** `.venv/bin/pytest tests/api` (requires the SUT running at `base_url`).
- **Default test accounts & seed data** (`sut/seed.py`, mirrored in `framework/config.py`):
  - Admin: `admin@example.com` / `Admin123!`
  - User: `user@example.com` / `User123!`
  - Sample products: `PROD-001`, `PROD-002`, `PROD-003`

## Framework & SUT Conventions
- **Client layer (`framework/client_api.py`):**
  - All HTTP calls go through `ClientAPI._request(...)` and return `ResponseAPI(status_code, body, text)`.
  - Keep client methods free of `assert` statements; return `ResponseAPI` and assert in tests/fixtures.
  - Pass `authenticated=True` for endpoints requiring a Bearer token, and `authenticated=False` for public/test endpoints.
  - Always close `ClientAPI` instances (via `try/finally: client.close()` in fixtures).
- **SUT API surface (`sut/routers/`):**
  - `GET /api/health` — health check (no auth).
  - `POST /api/auth/login`, `GET /api/auth/me` — JWT Bearer auth.
  - `GET /api/products` (auth), `POST /api/products` & `PATCH /api/products/{id}/stock` (admin).
  - `GET /api/orders`, `POST /api/orders` (auth), `PATCH /api/orders/{id}/status` (admin).
  - `POST /api/test/reset` — clears orders/products/users and re-seeds defaults (no auth; active when `ENABLE_TEST_ENDPOINTS=true` or `ENV=test`).
- **Configuration & ignored files:**
  - Do not modify `framework/config.py` or existing `tests/` unless explicitly asked.
  - Never commit `.env` or `sut.db` (both are gitignored).
