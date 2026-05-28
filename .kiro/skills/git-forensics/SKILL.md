---
name: "Git Forensics"
version: "1.0.0"
description: "Blame analysis, commit archaeology, code ownership, contribution stats, hotspot detection"
tags:
  - git
  - blame
  - code-ownership
  - hotspot-detection
  - contribution-stats
  - archaeology
---

# Git Forensics

## Kiedy używać
Aktywuj ten skill gdy:
- Investigating who wrote specific code and why (git blame, git log)
- Finding when a bug was introduced (commit archaeology)
- Analyzing code ownership and contribution patterns
- Detecting code hotspots (frequently changed files)
- Generating contribution statistics for teams
- Understanding code evolution over time

## Instrukcje

### Git Blame Analysis
```bash
# Basic blame (who last changed each line)
git blame src/auth.ts

# Blame with date and commit hash
git blame -l --date=short src/auth.ts

# Ignore whitespace changes
git blame -w src/auth.ts

# Ignore specific commits (e.g., formatting changes)
# Create .git-blame-ignore-revs file:
echo "abc1234  # Prettier formatting" >> .git-blame-ignore-revs
git config blame.ignoreRevsFile .git-blame-ignore-revs
git blame src/auth.ts  # skips formatting commits

# Blame a specific line range
git blame -L 50,70 src/auth.ts

# Show blame at a specific point in time
git blame abc1234^ -- src/auth.ts  # blame before commit abc1234
```

### Commit Archaeology
```bash
# Search commit messages
git log --grep="payment" --oneline

# Search code changes (pickaxe)
git log -S "processPayment" --oneline  # commits that add/remove this string
git log -G "process.*Payment" --oneline  # regex search in diffs

# Show all changes to a specific function
git log -L :processPayment:src/payment.ts

# Show file history with renames
git log --follow -- src/auth.ts

# Show commits that touched a specific file
git log --oneline -- src/auth.ts

# Show diff for a specific commit
git show abc1234 -- src/auth.ts
```

### Code Ownership
```bash
# Who has contributed most to a file
git shortlog -sn -- src/auth.ts
#  15  Alice
#   8  Bob
#   3  Charlie

# Who owns which directories (by commit count)
git shortlog -sn -- src/auth/
git shortlog -sn -- src/payments/

# CODEOWNERS file (GitHub/GitLab)
# .github/CODEOWNERS
/src/auth/       @alice @security-team
/src/payments/   @bob @payments-team
/infrastructure/ @devops-team
*.sql            @dba-team
```

### Hotspot Detection
```bash
# Most frequently changed files (last 6 months)
git log --since="6 months ago" --name-only --pretty=format: | \
  sort | uniq -c | sort -rn | head -20

# Files with most authors (high bus factor risk)
for f in $(find src -name "*.ts"); do
  authors=$(git shortlog -sn -- "$f" | wc -l)
  echo "$authors $f"
done | sort -rn | head -20

# Churn: lines added + removed per file
git log --since="3 months ago" --numstat --pretty=format: | \
  awk '{add[$3]+=$1; del[$3]+=$2} END {for(f in add) print add[f]+del[f], f}' | \
  sort -rn | head -20

# Hotspot = high churn + high complexity → refactoring candidate
```

### Contribution Statistics
```bash
# Commits per author (all time)
git shortlog -sn --all

# Commits per author (last quarter)
git shortlog -sn --since="3 months ago"

# Lines added/removed per author
git log --author="Alice" --numstat --pretty=format: | \
  awk '{add+=$1; del+=$2} END {print "Added:", add, "Removed:", del}'

# Activity by day of week
git log --format="%ad" --date=format:"%A" | sort | uniq -c | sort -rn

# Activity by hour
git log --format="%ad" --date=format:"%H" | sort | uniq -c | sort -rn
```

### Code Evolution
```bash
# How a file has grown over time
git log --oneline --follow -- src/auth.ts | wc -l  # total commits

# File size over time
for commit in $(git log --oneline --follow -- src/auth.ts | awk '{print $1}'); do
  lines=$(git show $commit:src/auth.ts 2>/dev/null | wc -l)
  date=$(git show -s --format=%ci $commit)
  echo "$date $lines"
done
```

## Przykłady

### Example: Finding when a bug was introduced
```bash
# Step 1: Find commits that changed the buggy function
git log -L :calculateTotal:src/order.ts --oneline

# Step 2: Narrow down with pickaxe
git log -S "roundingError" --oneline -- src/order.ts

# Step 3: Examine the suspicious commit
git show abc1234

# Step 4: Verify with bisect if needed
git bisect start HEAD v2.0.0
git bisect run npm test -- --grep "calculateTotal"
```

## Anty-wzorce

1. **Blame for blaming people**: git blame is for understanding context, not assigning fault
2. **Ignoring .git-blame-ignore-revs**: formatting commits pollute blame — always configure ignore file
3. **No CODEOWNERS**: unclear ownership leads to nobody reviewing critical changes
4. **Hotspots without action**: identifying hotspots is useless without refactoring plan
5. **Counting lines as productivity**: lines of code is a terrible metric — focus on impact and quality
6. **Ignoring file renames in history**: use `--follow` flag — otherwise history is lost at rename point
