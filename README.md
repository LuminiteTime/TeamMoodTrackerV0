# Team Mood Tracker

Team Mood Tracker is a lightweight internal application for agile teams to track team well-being.
It provides a FastAPI backend with SQLite persistence and a Streamlit frontend for submission and visualization.

## Features

1. Submit mood entries with user, mood rating, and comment.
2. Retrieve mood entries through a CRUD API.
3. View historical daily trend data.
4. Calculate average mood for a date range.
5. View mood distribution bar plots for a selected day and all-time.
6. Optional filtering and sorting are implemented for entry browsing.

## Architecture

The project follows a clean architecture split:

- `domain`: domain primitives (mood model and score mapping)
- `application`: use-case service layer and DTOs
- `infrastructure`: SQLite + SQLAlchemy implementation
- `presentation`: FastAPI routers and Streamlit frontend

## Run

```bash
poetry install
poetry run team-mood-api
poetry run streamlit run src/team_mood_tracker/frontend/streamlit_app.py
```

One-command run (backend + frontend):

```bash
make app
```

## API Docs

After starting backend, open:

- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

## Quality Gates

Run all project gates:

```bash
poetry run radon cc -a -s src/
poetry run radon mi -s src/
poetry run ruff check src/ tests/
poetry run black --check src/ tests/
poetry run mypy src/
poetry run pytest tests/
poetry run pytest --cov=src --cov-fail-under=80
poetry run bandit -r src/
poetry run pip-audit --ignore-vuln PYSEC-2022-42969
poetry run interrogate -vv src/
```

`PYSEC-2022-42969` comes from transitive dependency `py` required by `interrogate`.
At the moment, no fixed version is published upstream.

## Performance Check

```bash
poetry run locust -f locustfile.py --headless -u 10 -r 1 -t 1m
```

## CI

GitHub Actions workflow in `.github/workflows/ci.yml` runs all mandatory quality gates.
A pre-commit configuration is also included for local checks before push.
