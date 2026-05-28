---
name: "Git Workflow"
version: "1.0.0"
description: "Conventional commits, branch strategy, PR templates, merge strategies, conflict resolution"
tags:
  - git
  - version-control
  - conventional-commits
  - branching
---

# Git Workflow

## Kiedy używać
Przy pracy z systemem kontroli wersji Git. Aktywuj ten skill gdy:
- Tworzysz commity i chcesz zachować spójny format
- Projektujesz strategię branchowania
- Przygotowujesz Pull Request
- Rozwiązujesz konflikty merge
- Konfigurujesz CI/CD pipeline z Git hooks

## Instrukcje
1. **Conventional commits**: `<type>: <description>` — typy: feat, fix, refactor, docs, test, chore, perf, ci
2. **Commit message**: tryb rozkazujący, po angielsku, max 72 znaki, body oddzielone pustą linią
3. **Branch strategy**: `main` (produkcja), `develop` (integracja), `feature/nazwa`, `fix/nazwa`, `hotfix/nazwa`
4. **Atomic commits**: jeden commit = jedna logiczna zmiana, nie mieszaj refactoru z feature
5. **PR size**: max 300-500 linii zmian, większe PR dziel na mniejsze
6. **PR description**: co zmieniono, dlaczego, jak testować, screenshots (jeśli UI)
7. **Merge strategy**: squash merge dla feature branches, merge commit dla release branches
8. **Conflict resolution**: pull --rebase zamiast merge, rozwiązuj konflikty lokalnie
9. **Git hooks**: pre-commit (lint, format), commit-msg (conventional commits), pre-push (tests)
10. **Tags**: semver tags (`v1.2.3`) dla releases, annotated tags z opisem

## Przykłady

```bash
# Conventional commit examples
git commit -m "feat: add user registration endpoint"
git commit -m "fix: handle null email in user profile"
git commit -m "refactor: extract validation logic to separate module"
git commit -m "docs: update API documentation for v2 endpoints"
git commit -m "test: add integration tests for payment flow"
git commit -m "chore: update dependencies to latest versions"

# Commit with body
git commit -m "feat: add rate limiting to auth endpoints

Implements sliding window rate limiting with Redis.
Limits: 10 requests/minute for login, 3 for password reset.

Closes #123"
```

```bash
# Branch workflow
git checkout -b feature/user-registration
# ... work ...
git add -A
git commit -m "feat: add user registration form"
git push -u origin feature/user-registration
# Create PR → review → squash merge → delete branch
```

## Anty-wzorce
- Commity typu "fix", "update", "wip" bez opisu
- Ogromne commity z wieloma niezwiązanymi zmianami
- Praca bezpośrednio na `main` branch
- Force push na shared branches (`main`, `develop`)
- Merge conflicts rozwiązywane przez "accept all theirs/mine"
- PR z >1000 linii zmian (niemożliwe do sensownego review)
- Brak opisu w PR (reviewer nie wie co i dlaczego)
- Commity z secrets, .env, node_modules
