---
name: "Git Worktrees"
version: "1.0.0"
description: "Create isolated git worktrees for parallel development and safe experimentation"
tags:
  - git
  - worktrees
  - parallel
  - development
---

# Git Worktrees

## Kiedy używać
- Praca nad wieloma branches jednocześnie
- Izolowane środowisko dla eksperymentów
- Parallel development (feature + hotfix)
- Code review w osobnym worktree (nie trzeba stashować)

## Instrukcje
1. Utwórz worktree: `git worktree add ../feature-auth feature/auth`
2. Pracuj w worktree jak w normalnym repo
3. Każdy worktree ma własny working directory ale shared .git
4. Usuń po zakończeniu: `git worktree remove ../feature-auth`
5. Lista worktrees: `git worktree list`

### Smart Directory Selection
- Twórz worktrees w parent directory (nie wewnątrz repo)
- Naming convention: `{repo-name}-{branch-name}`
- Cleanup: `git worktree prune` usuwa stale entries

## Przykłady
```bash
# Create worktree for feature branch
git worktree add ../myapp-feature-auth feature/auth

# Create worktree for hotfix
git worktree add ../myapp-hotfix-login hotfix/login

# List all worktrees
git worktree list

# Remove when done
git worktree remove ../myapp-feature-auth
```

## Anty-wzorce
- Tworzenie worktrees wewnątrz repo (path conflicts)
- Zapominanie o cleanup (stale worktrees)
- Edycja tego samego pliku w wielu worktrees (merge conflicts)
