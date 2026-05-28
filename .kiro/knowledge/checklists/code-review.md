# Code Review Checklist

## Correctness
- [ ] Code does what the ticket/story describes
- [ ] Edge cases handled (null, empty, boundary values)
- [ ] Error handling is explicit (no swallowed exceptions)
- [ ] No off-by-one errors in loops/ranges

## Readability
- [ ] Variable and function names are descriptive
- [ ] Functions are small (<40 lines) and single-purpose
- [ ] No deep nesting (max 3 levels)
- [ ] Comments explain WHY, not WHAT
- [ ] No dead code or commented-out code

## Architecture
- [ ] Changes follow existing patterns and conventions
- [ ] No unnecessary coupling between modules
- [ ] Immutable data patterns used where appropriate
- [ ] DRY — no duplicated logic

## Performance
- [ ] No N+1 queries
- [ ] No unnecessary re-renders (React)
- [ ] Large lists use pagination or virtualization
- [ ] No blocking operations on main thread

## Security
- [ ] No hardcoded secrets or credentials
- [ ] User input validated and sanitized
- [ ] SQL queries parameterized
- [ ] No sensitive data in logs

## Testing
- [ ] Tests cover happy path
- [ ] Tests cover important edge cases
- [ ] Tests are readable and maintainable
- [ ] No flaky tests introduced
- [ ] Test names describe the behavior being tested

## Documentation
- [ ] Public API documented
- [ ] Breaking changes noted
- [ ] README updated if needed
