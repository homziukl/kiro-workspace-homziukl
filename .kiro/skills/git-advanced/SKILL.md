---
name: "Git Advanced"
version: "1.0.0"
description: "Interactive rebase, bisect, cherry-pick, reflog, subtree/submodule, sparse checkout, hooks (husky), GPG signing"
tags:
  - git
  - rebase
  - bisect
  - cherry-pick
  - reflog
  - submodule
  - hooks
  - gpg-signing
---

# Git Advanced

## Kiedy używać
Aktywuj ten skill gdy:
- Cleaning up commit history (interactive rebase, squash, fixup)
- Finding the commit that introduced a bug (git bisect)
- Cherry-picking commits between branches
- Recovering lost commits or branches (reflog)
- Managing dependencies with submodules or subtrees
- Setting up Git hooks (husky, pre-commit, commit-msg)
- Implementing GPG commit signing

## Instrukcje

### Interactive Rebase
```bash
# Rebase last 5 commits interactively
git rebase -i HEAD~5

# Commands in editor:
# pick   abc1234 feat: add login       ← keep as-is
# squash def5678 fix: login typo       ← merge into previous commit
# fixup  ghi9012 fix: another typo     ← merge, discard commit message
# reword jkl3456 feat: add dashboard   ← edit commit message
# edit   mno7890 feat: add settings    ← pause to amend
# drop   pqr1234 WIP: temp commit      ← remove commit

# Autosquash: commits prefixed with "fixup!" or "squash!" auto-arrange
git commit --fixup=abc1234
git rebase -i --autosquash HEAD~5
```

### Git Bisect
```bash
# Find the commit that introduced a bug
git bisect start
git bisect bad                    # current commit is broken
git bisect good v1.0.0            # this tag was working

# Git checks out middle commit — test it
# If broken:
git bisect bad
# If working:
git bisect good
# Repeat until git identifies the exact commit

# Automated bisect with test script:
git bisect start HEAD v1.0.0
git bisect run npm test           # auto-runs test at each step

git bisect reset                  # return to original branch
```

### Cherry-Pick
```bash
# Apply specific commit to current branch
git cherry-pick abc1234

# Cherry-pick range (exclusive start, inclusive end)
git cherry-pick abc1234..def5678

# Cherry-pick without committing (stage changes only)
git cherry-pick --no-commit abc1234

# Resolve conflicts during cherry-pick
git cherry-pick abc1234
# ... resolve conflicts ...
git add .
git cherry-pick --continue
```

### Reflog (Recovery)
```bash
# Show all ref changes (even deleted branches)
git reflog

# Recover deleted branch
git reflog | grep "checkout: moving from feature-x"
git checkout -b feature-x abc1234   # recreate from reflog entry

# Undo a bad rebase
git reflog
# Find the entry before rebase started
git reset --hard HEAD@{5}

# Reflog entries expire after 90 days (default)
```

### Git Hooks (Husky)
```bash
# Setup husky
npx husky init

# Pre-commit: lint staged files
echo "npx lint-staged" > .husky/pre-commit

# Commit-msg: validate conventional commits
echo 'npx commitlint --edit "$1"' > .husky/commit-msg

# Pre-push: run tests
echo "npm test" > .husky/pre-push
```

```json
// package.json — lint-staged config
{
  "lint-staged": {
    "*.{ts,tsx}": ["eslint --fix", "prettier --write"],
    "*.{css,scss}": ["prettier --write"],
    "*.{json,md}": ["prettier --write"]
  }
}
```

### GPG Signing
```bash
# Generate GPG key
gpg --full-generate-key

# Configure git to sign commits
git config --global user.signingkey YOUR_KEY_ID
git config --global commit.gpgsign true

# Sign a single commit
git commit -S -m "feat: signed commit"

# Verify signatures
git log --show-signature
```

## Przykłady

### Example: Clean up feature branch before merge
```bash
# On feature branch, rebase onto latest main
git fetch origin
git rebase -i origin/main
# Squash WIP commits, reword messages, drop temp commits
# Result: clean, logical commit history ready for merge
```

## Anty-wzorce

1. **Rewriting shared history**: never rebase or force-push commits already pushed to shared branches
2. **Cherry-pick instead of merge**: cherry-pick creates duplicate commits — prefer merge or rebase
3. **Ignoring reflog**: before panicking about lost work, check reflog — it's your safety net
4. **Submodules for active development**: submodules are painful for frequently changing deps — consider monorepo
5. **No pre-commit hooks**: relying on CI alone means broken commits reach remote — use local hooks
6. **Force push without lease**: `git push --force` overwrites others' work — use `--force-with-lease`
