# Warehouse Management API

Django 5.2 + Django REST Framework API for the WMS assessment.

## Requirements
- Python 3.12 or 3.13 recommended
- pip

## Local setup (Windows PowerShell)
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `.env` and set three different disposable passwords. Then:
```powershell
python manage.py makemigrations accounts warehouse pallets shuttle dashboard
python manage.py migrate --noinput
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000 --noreload
```
For macOS/Linux, activate with `source .venv/bin/activate`.

`SQLITE_PATH` controls the SQLite database file. The project uses SQLite locally. For hosted PostgreSQL, set `DATABASE_URL` to a persistent PostgreSQL connection string; `dj-database-url` and `psycopg` are included. Do not deploy SQLite on an ephemeral filesystem.

## API routes
- `POST /api/auth/login/` — `{ "username": "...", "password": "..." }`
- `POST /api/auth/refresh/`
- `GET /api/auth/me/`
- `GET /api/warehouse/locations/`
- `GET /api/pallets/`
- `POST /api/pallets/load/`
- `POST /api/pallets/unload/<location_code>/`
- `GET /api/pallets/movements/`
- `GET /api/shuttles/`
- `GET /api/dashboard/summary/` (Admin/Auditor)
- `GET /api/dashboard/history/` (Admin/Auditor)
- `GET/POST /api/users/` and `GET/PATCH/DELETE /api/users/<id>/` (Admin)

Authenticated requests use `Authorization: Bearer <access_token>`.

## Demo setup
`seed_demo` reads the six `EVAL_*` environment variables. It creates/updates the three demo accounts and idempotently creates locations, one shuttle, sample pallets and history. Hosted passwords must be different, disposable, 12–128 characters and contain no whitespace per the assessment. Never commit `.env`.

## Important implementation notes
- The conditional unique constraint permits at most one active pallet per storage location.
- Load/unload operations are atomic and record movements.
- A1 is the transfer point, not a storage slot. Unload marks the pallet unloaded and clears its storage location.
- Historical rows are reproducible synthetic snapshots; current dashboard counts are computed live.
- Run `python manage.py makemigrations ...` once to generate migration files and commit them before submission. The evaluator runs migrations, not `makemigrations`.
