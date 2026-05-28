---
name: "Variant Analysis"
version: "2.0.0"
description: "Find similar vulnerabilities across codebases using pattern-based analysis. 5-step process from Trail of Bits."
tags:
  - security
  - variant-analysis
  - codeql
  - semgrep
  - trail-of-bits
---

# Variant Analysis (Trail of Bits)

## Kiedy używać
- Znaleziono podatność i trzeba szukać podobnych instancji w codebase
- Budowanie lub refining CodeQL/Semgrep queries
- Systematyczny audit kodu po odkryciu initial issue
- Hunting bug variants across codebase

## Instrukcje

### 5-Step Process

#### Step 1: Understand the Original Issue
Zanim zaczniesz szukać, głęboko zrozum znany bug:
- Co jest root cause? Nie symptom, ale DLACZEGO jest podatny
- Jakie warunki są wymagane? Control flow, data flow, state
- Co czyni go exploitable? User control, missing validation

#### Step 2: Create an Exact Match
Zacznij od pattern który pasuje TYLKO do znanej instancji:
```bash
rg -n "exact_vulnerable_code_here"
```
Weryfikacja: czy pasuje do dokładnie JEDNEJ lokalizacji (oryginał)?

#### Step 3: Identify Abstraction Points
| Element | Keep Specific | Can Abstract |
|---------|---------------|--------------|
| Function name | If unique to bug | If pattern applies to family |
| Variable names | Never | Always use metavariables |
| Literal values | If value matters | If any value triggers bug |
| Arguments | If position matters | Use `...` wildcards |

#### Step 4: Iteratively Generalize
Zmieniaj JEDEN element na raz:
1. Uruchom pattern
2. Review ALL new matches
3. Klasyfikuj: true positive czy false positive?
4. Jeśli FP rate akceptowalny → generalizuj następny element
5. Jeśli FP rate za wysoki → cofnij i spróbuj innej abstrakcji
STOP gdy false positive rate przekracza ~50%

#### Step 5: Analyze and Triage Results
Dla każdego match dokumentuj:
- Location: plik, linia, funkcja
- Confidence: High/Medium/Low
- Exploitability: Reachable? Controllable inputs?
- Priority: Based on impact and exploitability

### Tool Selection
| Scenariusz | Narzędzie | Dlaczego |
|------------|-----------|----------|
| Quick surface search | ripgrep | Szybki, zero setup |
| Simple pattern matching | Semgrep | Łatwa składnia, nie wymaga build |
| Data flow tracking | Semgrep taint / CodeQL | Śledzi wartości między funkcjami |
| Cross-function analysis | CodeQL | Najlepsza interprocedural analysis |
| Non-building code | Semgrep | Działa na niekompletnym kodzie |

## Przykłady
Bug w `api/handlers/` → szukaj w CAŁYM codebase, nie tylko w tym katalogu.
Bug używa `isAuthenticated` → szukaj też `isActive`, `isAdmin`, `isVerified`.
Root cause: "return allow when condition is false" → szukaj też: null equality bypasses, inverted conditionals, doc/code mismatches.

## Anty-wzorce
- Narrow Search Scope — szukanie tylko w module gdzie znaleziono bug
- Pattern Too Specific — szukanie tylko exact attribute z oryginalnego buga
- Single Vulnerability Class — focus na jednej manifestacji root cause
- Missing Edge Cases — testowanie tylko z "normalnymi" scenariuszami
- Stopping at 50%+ FP rate without trying different abstraction
