SHELL := /bin/bash

.PHONY: help install app run api ui test quality perf

help:
	@echo "Team Mood Tracker commands:"
	@echo "  make install   - install dependencies via Poetry"
	@echo "  make app       - run backend + frontend together"
	@echo "  make run       - same as 'make app'"
	@echo "  make api       - run FastAPI backend only"
	@echo "  make ui        - run Streamlit frontend only"
	@echo "  make test      - run tests with coverage gate"
	@echo "  make quality   - run all quality checks"
	@echo "  make perf      - run locust performance check (requires running API)"

install:
	poetry install

app: run

run:
	@echo "Starting backend on http://127.0.0.1:8000 ..."
	@echo "Starting frontend on http://localhost:8501 ..."
	@set -m; \
	poetry run team-mood-api & \
	API_PID=$$!; \
	trap 'echo ""; echo "Stopping backend..."; kill $$API_PID >/dev/null 2>&1 || true' INT TERM EXIT; \
	sleep 2; \
	poetry run streamlit run src/team_mood_tracker/frontend/streamlit_app.py; \
	wait $$API_PID

api:
	poetry run team-mood-api

ui:
	poetry run streamlit run src/team_mood_tracker/frontend/streamlit_app.py

test:
	poetry run pytest --cov=src --cov-fail-under=80

quality:
	poetry run radon cc -a -s src/
	poetry run radon mi -s src/
	poetry run ruff check src/ tests/
	poetry run black --check src/ tests/
	poetry run mypy src/
	poetry run pytest --cov=src --cov-fail-under=80
	poetry run bandit -r src/
	poetry run pip-audit --ignore-vuln PYSEC-2022-42969
	poetry run interrogate -vv src/

perf:
	poetry run locust -f locustfile.py --host http://127.0.0.1:8000 --headless -u 10 -r 1 -t 1m
