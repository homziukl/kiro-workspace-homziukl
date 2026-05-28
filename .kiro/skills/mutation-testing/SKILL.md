---
name: "Mutation Testing"
version: "1.0.0"
description: "Stryker, mutmut, pitest, mutation score, surviving mutants analysis"
tags:
  - mutation-testing
  - stryker
  - pitest
  - mutmut
  - test-quality
  - code-coverage
---

# Mutation Testing

## Kiedy używać
Aktywuj ten skill gdy:
- Ocena jakości istniejących testów (czy testy naprawdę wykrywają błędy?)
- Analiza mutation score i identyfikacja surviving mutants
- Konfiguracja Stryker (JS/TS), pitest (Java), mutmut (Python)
- Poprawa test suite po analizie mutacji
- Uzasadnienie inwestycji w lepsze testy (metryki jakości)
- Porównanie mutation testing vs code coverage
- Komenda `#qa-plan` aktywuje ten skill w kontekście strategii testowania

## Instrukcje

### Core Concept
Mutation testing answers: "If I introduce a bug, will my tests catch it?"

1. Tool creates **mutants** — small changes to source code (e.g., `>` → `>=`, `true` → `false`)
2. Runs your test suite against each mutant
3. If tests fail → mutant is **killed** (good — tests detected the bug)
4. If tests pass → mutant **survived** (bad — tests missed the bug)

```
Mutation Score = killed mutants / total mutants × 100%
```

Target: **80%+ mutation score** for critical business logic.

### Mutation Operators (common)
| Operator | Original | Mutant | Category |
|----------|----------|--------|----------|
| Arithmetic | `a + b` | `a - b` | AOR |
| Relational | `a > b` | `a >= b` | ROR |
| Logical | `a && b` | `a \|\| b` | LOR |
| Negation | `if (x)` | `if (!x)` | Negate |
| Return | `return true` | `return false` | Return |
| Remove | `list.add(x)` | *(removed)* | Statement deletion |
| Constant | `x = 0` | `x = 1` | Constant replacement |

### Stryker (JavaScript/TypeScript)
```bash
# Install
npm install --save-dev @stryker-mutator/core @stryker-mutator/jest-runner
npx stryker init  # interactive setup
```

```json
// stryker.config.json
{
  "mutator": { "excludedMutations": ["StringLiteral"] },
  "testRunner": "jest",
  "reporters": ["html", "clear-text", "progress"],
  "coverageAnalysis": "perTest",
  "thresholds": { "high": 80, "low": 60, "break": 50 },
  "mutate": ["src/**/*.ts", "!src/**/*.test.ts", "!src/**/*.d.ts"]
}
```

```bash
npx stryker run  # run mutation testing
# Output: mutation score, surviving mutants with file:line
```

### pitest (Java/Kotlin)
```xml
<!-- pom.xml -->
<plugin>
  <groupId>org.pitest</groupId>
  <artifactId>pitest-maven</artifactId>
  <version>1.15.0</version>
  <configuration>
    <targetClasses><param>com.example.service.*</param></targetClasses>
    <targetTests><param>com.example.service.*Test</param></targetTests>
    <mutationThreshold>80</mutationThreshold>
    <outputFormats><param>HTML</param></outputFormats>
  </configuration>
</plugin>
```

```bash
mvn org.pitest:pitest-maven:mutationCoverage
# Report: target/pit-reports/index.html
```

### mutmut (Python)
```bash
pip install mutmut
mutmut run --paths-to-mutate=src/  # run mutation testing
mutmut results                      # show summary
mutmut show 42                      # show specific surviving mutant
mutmut html                         # generate HTML report
```

```ini
# setup.cfg
[mutmut]
paths_to_mutate=src/
tests_dir=tests/
runner=python -m pytest -x --tb=short
```

### Analyzing Surviving Mutants
When a mutant survives, investigate:
1. **Missing test**: no test covers this code path → write a new test
2. **Weak assertion**: test covers the code but doesn't assert the result → strengthen assertions
3. **Equivalent mutant**: mutation doesn't change behavior (e.g., `x * 1` → `x * -1` where x is always 0) → ignore
4. **Test gap in edge case**: test covers happy path but not boundary → add edge case test

### CI Integration
```yaml
# GitHub Actions — mutation testing gate
- name: Run mutation tests
  run: npx stryker run
- name: Check mutation score
  run: |
    SCORE=$(cat reports/mutation/mutation.json | jq '.schemaVersion' )
    if [ "$SCORE" -lt 80 ]; then echo "Mutation score below 80%"; exit 1; fi
```

### Incremental Mutation Testing
Full mutation runs are slow. Use incremental mode for CI:
```bash
# Stryker: only mutate changed files
npx stryker run --incremental --incrementalFile=stryker-incremental.json

# pitest: incremental analysis
mvn pitest:mutationCoverage -DwithHistory
```

## Przykłady

### Example: Surviving mutant analysis
```typescript
// Source code
function calculateDiscount(price: number, isPremium: boolean): number {
  if (isPremium) return price * 0.8;  // 20% discount
  return price;
}

// Mutant: changed 0.8 → 0.2 — if this survives, test doesn't check discount amount
// Fix: add assertion expect(calculateDiscount(100, true)).toBe(80);
```

### Example: Mutation score improvement workflow
1. Run `npx stryker run` → score: 62%
2. Analyze surviving mutants in HTML report
3. Group by file — focus on files with most survivors
4. Write targeted tests for uncovered mutations
5. Re-run → score: 84%

### Example: Equivalent mutant
```python
# Original: return sorted(items, key=lambda x: x.name)
# Mutant:   return sorted(items, key=lambda x: x.name, reverse=False)
# This is equivalent — reverse=False is the default. Mark as ignored.
```

## Anty-wzorce

1. **Chasing 100% mutation score**: equivalent mutants make 100% impossible — aim for 80%+ on critical code
2. **Running on entire codebase**: mutation testing is slow — focus on business-critical modules
3. **Ignoring equivalent mutants**: they inflate the "surviving" count — identify and exclude them
4. **Using mutation testing without good coverage first**: fix coverage gaps before mutation testing
5. **No incremental mode in CI**: full mutation runs on every PR are too slow — use incremental
6. **Writing tests just to kill mutants**: tests should verify behavior, not chase mutation score
7. **Mutating generated code or DTOs**: no value in mutating getters/setters — exclude them
8. **Not reviewing the HTML report**: the report shows exactly which lines need better tests — read it
