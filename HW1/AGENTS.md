# AGENTS.md — Project guide for AI agents

## Rules

- Prefer changing existing code over adding new files when the task allows it.
- Do not commit or run destructive git commands unless the user asks.
- Keep dependencies aligned with `pyproject.toml` (Poetry); do not add new deps without need.
- When editing Python, respect existing structure: `app/` for API and services, `dashboard/` for Streamlit, `proto/` for gRPC.

## Commands

- **Install deps:** `poetry install`
- **Run REST API:** `poetry run uvicorn app.main:app --reload`
- **Run gRPC server:** `poetry run python grpc_server.py`
- **Run dashboard:** `poetry run streamlit run dashboard/app.py`
- **Docker/Infra:** use `make` from repo root (e.g. `make start`, `make minikube-start`). See `Makefile` for full list.

## Code style

- **Formatter:** Black, line-length 100, target Python 3.10 (`pyproject.toml`).
- **Linter:** Flake8 for style/errors.
- **Types:** mypy; keep type hints on public APIs and new code.
- **Naming:** snake_case for functions/variables, PascalCase for classes; clear, short names.

## Linters and tests

Before considering a coding task done, **include in your plan** (and run when relevant):

1. **Lint / format**
  - Format: `poetry run black .`
  - Lint: `poetry run flake8 .` (or `poetry run flake8 app/ dashboard/` to limit scope)
  - Types: `poetry run mypy app/` (and `dashboard/` if you changed it)
2. **Tests**
  - Run: `poetry run pytest`
  - With coverage: `poetry run pytest --cov=app --cov-report=term-missing`
  - If adding async code, ensure `pytest-asyncio` is used as in `pyproject.toml`.

Always run at least **black** and **pytest** (and flake8/mypy when touching Python) before marking the task complete. If the project has no tests yet, still mention “run `poetry run pytest`” in the plan so tests are added or run once they exist.

---

