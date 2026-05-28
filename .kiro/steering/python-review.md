---
inclusion: manual
description: "Python code review: PEP 8, type hints, async, security"
---

# Python Review — Python code review workflow

## Checklist
1. Type hints — czy wszystkie publiczne funkcje mają type hints?
2. PEP 8 — uruchom `ruff check`
3. Async patterns — czy async/await jest używany poprawnie? Brak mieszania sync/async?
4. Error handling — czy wyjątki są łapane specyficznie (nie bare `except:`)?
5. Security — uruchom `bandit` dla security scan
6. Testing — czy są testy? Coverage 80%+? Fixtures w conftest.py?
7. Imports — czy są posortowane? (ruff/isort)
8. Docstrings — czy publiczne funkcje mają docstringi (Google Style)?
9. Dependencies — czy nowe zależności są uzasadnione?
10. Django/FastAPI — czy wzorce frameworka są przestrzegane?
