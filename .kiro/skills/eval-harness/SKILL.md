---
name: "Eval Harness"
version: "1.0.0"
description: "Eval-driven development, checkpoint vs continuous evals, grader types, pass@k metrics"
tags:
  - evaluation
  - metrics
  - grading
  - quality-assurance
  - llm-testing
---

# Eval Harness

## Kiedy używać
Przy ewaluacji jakości kodu lub outputu agenta. Aktywuj ten skill gdy:
- Chcesz zmierzyć jakość generowanego kodu
- Konfigurujesz system ewaluacji (checkpoint lub continuous)
- Definiujesz kryteria oceny (graders)
- Porównujesz różne podejścia/modele
- Budujesz pipeline eval-driven development

## Instrukcje
1. **Eval types**: checkpoint evals (po milestone) vs continuous evals (po każdej zmianie)
2. **Grader types**: exact match, fuzzy match, LLM-as-judge, custom function, human review
3. **Pass@k metric**: prawdopodobieństwo że co najmniej 1 z k prób jest poprawna
4. **Test harness**: zdefiniuj input → expected output → grader → score
5. **Baseline**: zawsze miej baseline do porównania (poprzednia wersja, naive approach)
6. **Dataset**: min. 20-50 test cases dla statystycznej istotności
7. **Scoring**: 0.0-1.0 per test case, agregacja: mean, median, p95
8. **Regression**: alert gdy score spada >5% vs baseline
9. **Iteration**: eval → analyze failures → improve → re-eval (nie optymalizuj pod eval)
10. **Documentation**: zapisuj wyniki evals z datą, wersją, konfiguracją

## Przykłady

```typescript
// Eval harness structure
interface EvalCase {
  id: string;
  input: string;
  expectedOutput: string;
  grader: 'exact' | 'fuzzy' | 'llm-judge' | 'custom';
  metadata?: Record<string, string>;
}

interface EvalResult {
  caseId: string;
  score: number;       // 0.0 - 1.0
  passed: boolean;     // score >= threshold
  actualOutput: string;
  reasoning?: string;  // for LLM-as-judge
}

// Example eval cases
const evalCases: EvalCase[] = [
  {
    id: 'sql-injection-detection',
    input: 'const q = `SELECT * FROM users WHERE id = ${id}`',
    expectedOutput: 'VULNERABILITY: SQL injection',
    grader: 'fuzzy',
  },
  {
    id: 'clean-code-suggestion',
    input: 'function f(x,y,z) { if(x) { if(y) { return z; } } }',
    expectedOutput: 'Refactor: reduce nesting with early returns',
    grader: 'llm-judge',
  },
];
```

```markdown
# Eval report
## Eval Run: 2024-12-15 v2.1.0
- **Dataset**: 50 test cases (security: 20, code-quality: 15, refactoring: 15)
- **Pass@1**: 0.82 (41/50)
- **Mean score**: 0.87
- **Regression vs v2.0.0**: +3% (improvement)
- **Failures**: 9 cases — 5 edge cases, 4 ambiguous grading
```

## Anty-wzorce
- Optymalizacja pod eval zamiast pod rzeczywistą jakość (overfitting)
- Za mały dataset (<10 cases) — brak statystycznej istotności
- Brak baseline do porównania (nie wiadomo czy jest lepiej czy gorzej)
- Tylko exact match grading (zbyt restrykcyjne dla kreatywnych zadań)
- Brak analizy failures (uruchamianie eval bez uczenia się z błędów)
- Eval bez wersjonowania (nie wiadomo co się zmieniło między runami)
