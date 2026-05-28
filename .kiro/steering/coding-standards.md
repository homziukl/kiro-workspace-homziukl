---
inclusion: always
description: "Coding standards: naming, formatting, file structure, immutability, git workflow, code review"
---

# Coding Standards

## General Principles
- Readability > cleverness. DRY, KISS, YAGNI, Single Responsibility
- Max function length: 30-40 lines. Max nesting: 3 levels (use early return)
- Always handle errors — never ignore exceptions or rejected promises
- Comments in English, explain WHY not WHAT

## Naming
- Variables/functions: camelCase (JS/TS) or snake_case (Python)
- Classes/components: PascalCase. Constants: UPPER_SNAKE_CASE
- Files: kebab-case (`user-profile.ts`) or snake_case for Python
- Folders: kebab-case. Booleans: prefix with is/has/can/should

## Formatting
- Indentation: 2 spaces (JS/TS/HTML/CSS), 4 spaces (Python)
- Quotes: single in JS/TS, double in Python/HTML
- Semicolons: yes in JS/TS. Trailing commas: yes
- Max line length: 100 (soft), 120 (hard)
- Group imports: external → internal → relative → types

## File Structure
- One component/class per file
- Named exports over default exports
- Types in separate `types.ts` or at top of file if short
- Tests next to code or in `__tests__/`

## Immutability (critical)
- ALWAYS create new objects, NEVER mutate existing
- Use spread, Object.assign(), map/filter/reduce instead of push/splice
- React: never mutate state directly — always setState/dispatch with new object

## Git Workflow
- Commit format: `<type>: <description>` (feat, fix, refactor, docs, test, chore, perf, ci)
- Imperative mood, English, max 72 chars. Body separated by blank line
- PR: analyze full commit history, use `git diff [base]...HEAD`, include test plan
- Branches: main (prod), develop (integration), feature/*, fix/*, hotfix/*

## Code Review Checklist
- [ ] Readable, well-named code
- [ ] Functions <50 lines, files <800 lines
- [ ] No deep nesting (>4 levels)
- [ ] Proper error handling
- [ ] No hardcoded values
- [ ] Immutable patterns used
- [ ] Input validation at boundaries
- [ ] Tests cover happy path + edge cases
- [ ] No console.log/print in production code
