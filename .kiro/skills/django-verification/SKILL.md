---
name: "Django Verification"
version: "1.0.0"
description: "Django verification loops, manage.py check, migration check, collectstatic, security check, deployment checklist"
tags:
  - django
  - verification
  - deployment
  - migrations
  - health-check
---

# Django Verification

## Kiedy używać
Przy weryfikacji aplikacji Django przed deploymentem. Aktywuj ten skill gdy:
- Przygotowujesz aplikację do deploymentu
- Chcesz sprawdzić spójność migracji
- Weryfikujesz konfigurację bezpieczeństwa
- Uruchamiasz pełny verification loop dla Django

## Instrukcje
1. **System check**: `python manage.py check` — wykrywa typowe problemy konfiguracji
2. **Deploy check**: `python manage.py check --deploy` — sprawdza security settings
3. **Migration check**: `python manage.py makemigrations --check --dry-run` — czy są niezaaplikowane zmiany
4. **Migration conflicts**: `python manage.py showmigrations` — sprawdź czy nie ma konfliktów
5. **Static files**: `python manage.py collectstatic --noinput` — zbierz static files
6. **Tests**: `pytest --cov=apps -x` — uruchom testy z coverage, stop on first failure
7. **Linting**: `ruff check .` + `mypy apps/` — linting i type checking
8. **Security**: `bandit -r apps/` — security scan kodu Python
9. **Dependencies**: `pip-audit` — sprawdź znane podatności w dependencies
10. **Database**: sprawdź czy migracje są backward-compatible (rollback possible)

## Przykłady

```bash
# Full Django verification loop
#!/bin/bash
set -e

echo "=== Django Verification Loop ==="

echo "1. System check..."
python manage.py check

echo "2. Deploy security check..."
python manage.py check --deploy

echo "3. Migration check..."
python manage.py makemigrations --check --dry-run

echo "4. Running tests..."
pytest --cov=apps --cov-report=term-missing -x

echo "5. Linting..."
ruff check .

echo "6. Type checking..."
mypy apps/

echo "7. Security scan..."
bandit -r apps/ -ll

echo "8. Dependency audit..."
pip-audit

echo "9. Static files..."
python manage.py collectstatic --noinput --clear

echo "=== All checks passed! ==="
```

```markdown
# Pre-deployment checklist
- [ ] `manage.py check --deploy` passes
- [ ] All migrations applied and no pending changes
- [ ] Tests pass with >80% coverage
- [ ] No ruff/mypy errors
- [ ] No bandit high/medium findings
- [ ] No pip-audit vulnerabilities
- [ ] Static files collected
- [ ] DEBUG = False
- [ ] SECRET_KEY from environment variable
- [ ] ALLOWED_HOSTS configured
- [ ] Database backup taken
```

## Anty-wzorce
- Deploy bez `manage.py check --deploy` (brak security verification)
- Ignorowanie migration conflicts (data corruption risk)
- Brak testów przed deploymentem
- `collectstatic` pominięte (brakujące CSS/JS na produkcji)
- Deploy z `DEBUG = True`
- Brak backup bazy danych przed migracjami
- Pomijanie `pip-audit` (znane podatności w dependencies)
