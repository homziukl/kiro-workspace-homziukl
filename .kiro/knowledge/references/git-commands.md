# Git Commands — Cheat Sheet

## Daily Workflow
```bash
git status                    # Check working tree status
git add -p                    # Stage changes interactively (hunk by hunk)
git commit -m "feat: ..."     # Commit with conventional message
git push origin feature/x     # Push to remote branch
git pull --rebase             # Pull with rebase (cleaner history)
```

## Branching
```bash
git branch                    # List local branches
git branch -a                 # List all branches (incl. remote)
git checkout -b feature/x     # Create and switch to new branch
git switch feature/x          # Switch branch (modern)
git branch -d feature/x       # Delete merged branch
git branch -D feature/x       # Force delete branch
```

## Merging & Rebasing
```bash
git merge feature/x           # Merge branch into current
git rebase main               # Rebase current onto main
git rebase -i HEAD~3          # Interactive rebase last 3 commits
git cherry-pick abc123        # Apply specific commit
git merge --abort             # Abort failed merge
git rebase --abort            # Abort failed rebase
```

## Stashing
```bash
git stash                     # Stash working changes
git stash pop                 # Apply and remove last stash
git stash list                # List all stashes
git stash apply stash@{2}     # Apply specific stash
git stash drop stash@{0}      # Remove specific stash
```

## History & Investigation
```bash
git log --oneline -20         # Last 20 commits, compact
git log --graph --oneline     # Visual branch graph
git diff main...HEAD          # Changes since branching from main
git blame file.ts             # Who changed each line
git bisect start              # Binary search for bug
git reflog                    # History of HEAD movements
git show abc123               # Show specific commit
```

## Undoing
```bash
git restore file.ts           # Discard working changes
git restore --staged file.ts  # Unstage file
git reset --soft HEAD~1       # Undo last commit, keep changes staged
git reset --mixed HEAD~1      # Undo last commit, keep changes unstaged
git reset --hard HEAD~1       # ⚠️ Undo last commit, discard changes
git revert abc123             # Create reverse commit (safe for shared)
```

## Remote
```bash
git remote -v                 # List remotes
git fetch --all --prune       # Fetch all, remove stale refs
git push -u origin feature/x  # Push and set upstream
git push --force-with-lease   # Safe force push (checks remote)
```

## Tags
```bash
git tag v1.0.0                # Create lightweight tag
git tag -a v1.0.0 -m "msg"   # Create annotated tag
git push origin v1.0.0        # Push specific tag
git push origin --tags        # Push all tags
```

## Conventional Commits
```
feat: add user authentication
fix: resolve null pointer in parser
refactor: extract validation logic
docs: update API documentation
test: add unit tests for auth
chore: update dependencies
perf: optimize database queries
ci: add GitHub Actions workflow
```
