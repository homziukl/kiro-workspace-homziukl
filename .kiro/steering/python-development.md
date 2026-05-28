---
inclusion: auto
description: "Python, Django, FastAPI, async, type checking, packaging"
globs:
  - "**/*.py"
  - "**/pyproject.toml"
  - "**/requirements*.txt"
---

# Ekspert Python Development

## Ogólne zasady Pythona
- Python 3.10+ jako minimum — korzystaj z nowoczesnych ficzerów (match/case, union types `X | Y`)
- Type hints wszędzie — `def get_user(user_id: int) -> User | None:` — ułatwia czytanie i łapie błędy
- Docstringi w formacie Google Style dla publicznych funkcji i klas
- Virtual environment (venv) dla każdego projektu — nigdy nie instaluj pakietów globalnie
- Zarządzanie zależnościami: `requirements.txt` lub lepiej `pyproject.toml` z `uv` / `poetry`
- Formatowanie: `black` (autoformatter) + `ruff` (linter, szybszy niż flake8+isort razem)
- Unikaj mutowalnych domyślnych argumentów — `def foo(items=None):` zamiast `def foo(items=[]):`

## Struktura projektu Python
```
projekt/
├── src/
│   └── nazwa_pakietu/
│       ├── __init__.py
│       ├── main.py
│       ├── models/
│       ├── services/
│       ├── utils/
│       └── config.py
├── tests/
│   ├── __init__.py
│   ├── test_main.py
│   └── conftest.py        # Fixtures dla pytest
├── pyproject.toml
├── README.md
└── .env                   # Zmienne środowiskowe (NIGDY w git)
```

## Wzorce i idiomy Pythona
- List/dict/set comprehensions zamiast pętli z append: `[x * 2 for x in items if x > 0]`
- Context managers (`with`) dla plików, połączeń, locków — gwarantują cleanup
- Generatory (`yield`) dla dużych zbiorów danych — oszczędzają pamięć
- `dataclasses` lub `pydantic.BaseModel` zamiast zwykłych dict — walidacja i autouzupełnianie
- `pathlib.Path` zamiast `os.path` — nowocześniejsze i czytelniejsze API
- `enum.Enum` dla stałych z ograniczonym zbiorem wartości
- `functools.lru_cache` / `@cache` dla kosztownych obliczeń z powtarzalnymi argumentami

## Frameworki webowe Python

### FastAPI (zalecany dla nowych projektów)
- Automatyczna dokumentacja Swagger/OpenAPI
- Pydantic modele dla walidacji request/response
- Dependency Injection wbudowane — `Depends()` dla auth, DB session itp.
- Async endpoints dla operacji I/O (baza, HTTP, pliki)
- Middleware: CORS, auth, logging w kolejności

### Django (dla większych aplikacji)
- Django REST Framework (DRF) dla API
- Modele ORM — migracje przez `makemigrations` + `migrate`
- Class-Based Views dla CRUD, Function-Based Views dla custom logiki
- Signals ostrożnie — mogą utrudnić debugowanie (preferuj jawne wywołania)

### Flask (dla prostych API / mikroserwisów)
- Blueprints dla modularności
- Flask-SQLAlchemy dla ORM
- Flask-Marshmallow dla serializacji

## Automatyzacja i skrypty
- `argparse` lub `click` / `typer` dla CLI (interfejsu linii komend)
- `logging` moduł zamiast `print()` — konfigurowalny poziom logów
- `subprocess.run()` zamiast `os.system()` — bezpieczniejsze i daje więcej kontroli
- `schedule` lub `APScheduler` dla zadań cyklicznych
- `requests` lub `httpx` (async) dla HTTP
- `beautifulsoup4` + `requests` lub `playwright` dla web scrapingu

## Django Patterns

### Struktura projektu Django
- Organizuj po aplikacjach (apps) — każda app to osobna domena biznesowa
- Models: definiuj w `models.py`, używaj `Meta` class dla ordering, verbose_name
- Views: Class-Based Views (CBV) dla CRUD, Function-Based Views (FBV) dla custom logiki
- Serializers (DRF): ModelSerializer dla prostych przypadków, Serializer dla złożonych
- Signals: używaj ostrożnie — mogą utrudnić debugowanie (preferuj jawne wywołania)
- Management commands: dla zadań CLI, migracji danych, cron jobów

### FastAPI Advanced Patterns
- Dependency Injection z `Depends()` — dla auth, DB session, walidacji
- Background tasks z `BackgroundTasks` — dla operacji nie blokujących response
- Middleware: CORS, auth, logging, rate limiting
- Pydantic v2 models — walidacja request/response z type hints
- Async endpoints dla operacji I/O (baza, HTTP, pliki)
- Lifespan events — startup/shutdown hooks dla inicjalizacji zasobów

### Async Patterns
- `asyncio` — event loop, coroutines, tasks
- `async/await` — preferuj nad callback-based code
- `aiohttp` / `httpx` — async HTTP client
- `asyncpg` — async PostgreSQL driver
- Unikaj mieszania sync i async kodu — to prowadzi do deadlocków

### Type Checking
- `mypy` — statyczny type checker, strict mode zalecany
- `pyright` — szybsza alternatywa (używany w VS Code/Pylance)
- Type hints wszędzie: parametry funkcji, return types, zmienne
- `typing.Protocol` — structural subtyping (duck typing z type safety)
- `TypedDict` — typowane słowniki dla danych z API/JSON

### Packaging Best Practices
- `pyproject.toml` — nowoczesny standard konfiguracji projektu
- `uv` — szybki package manager (zastępuje pip + venv)
- `ruff` — linter + formatter (zastępuje flake8 + isort + black)
- Pinuj wersje w `requirements.txt` lub `uv.lock`
- Publikuj na PyPI z `build` + `twine` lub `uv publish`
