---
inclusion: auto
description: "Python type hints, ruff linting, pytest, virtual env, packaging"
globs:
  - "**/*.py"
  - "**/pyproject.toml"
  - "**/requirements*.txt"
---

# Python Rules — reguły specyficzne dla Pythona

## Type Hints
- Type hints na KAŻDEJ publicznej funkcji: `def get_user(user_id: int) -> User | None:`
- `from __future__ import annotations` dla forward references
- `typing.Protocol` dla structural subtyping
- `TypedDict` dla typowanych słowników

## Linting & Formatting
- `ruff` — linter + formatter (zastępuje flake8 + isort + black)
- `ruff check --fix` — auto-fix
- `ruff format` — formatowanie
- Konfiguracja w `pyproject.toml` sekcja `[tool.ruff]`

## Testing
- `pytest` jako standard — fixtures, parametrize, plugins
- `conftest.py` dla shared fixtures
- `pytest-cov` dla coverage: `pytest --cov=src --cov-report=html`
- `pytest-asyncio` dla testów async
- `hypothesis` dla property-based testing

## Virtual Environment
- `uv` (zalecany) lub `venv` dla izolacji
- `pyproject.toml` dla konfiguracji projektu
- Nigdy nie instaluj pakietów globalnie
- `uv.lock` lub `requirements.txt` z pinowanymi wersjami

## Packaging
- `pyproject.toml` — nowoczesny standard (PEP 621)
- `uv build` + `uv publish` dla publikacji na PyPI
- `src/` layout: `src/package_name/` zamiast flat layout
