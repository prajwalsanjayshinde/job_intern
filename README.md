## Job Tracker API

Internship-ready REST API with:
- **Versioning**: `/api/v1/*`
- **OpenAPI/Swagger**: `/docs` and `/openapi.json`
- **Rate limiting**: default per-route limit
- **Persistence**: SQLite (file-based by default)
- **Tests**: pytest + coverage

### Quickstart (Windows PowerShell)

```bash
cd job-tracker-api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open:
- `http://127.0.0.1:8000/docs`

### Run tests

```bash
python -m pytest
```

### Postman

Import `postman_collection.json` and set `baseUrl` to your server (default `http://127.0.0.1:8000`).

### Environment variables

- `DATABASE_URL` (optional): defaults to `sqlite:///./job_tracker.db`
- `RATE_LIMIT_DEFAULT` (optional): defaults to `100/minute`

