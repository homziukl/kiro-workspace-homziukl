---
name: "CodeQL Analysis"
version: "1.0.0"
description: "CodeQL query writing, variant analysis, taint tracking, custom queries"
tags:
  - codeql
  - security
  - static-analysis
  - taint-tracking
  - variant-analysis
---

# CodeQL Analysis

## Kiedy używać
Przy statycznej analizie bezpieczeństwa kodu z CodeQL. Aktywuj ten skill gdy:
- Szukasz podatności bezpieczeństwa w codebase
- Chcesz napisać custom CodeQL query dla specyficznego wzorca
- Robisz variant analysis (szukasz podobnych podatności po znalezieniu jednej)
- Konfigurujesz taint tracking (śledzenie przepływu danych od źródła do ujścia)

## Instrukcje
1. **Taint tracking**: zdefiniuj source (user input), sink (dangerous operation), sanitizer (validation)
2. **Data flow analysis**: śledź przepływ danych przez aplikację — od wejścia do wyjścia
3. **Variant analysis**: po znalezieniu podatności, napisz query szukający podobnych wzorców w całym codebase
4. **Custom queries**: pisz queries w QL language — predykaty, klasy, data flow configurations
5. **Query suites**: grupuj powiązane queries w suites (security, quality, performance)
6. **CI integration**: uruchamiaj CodeQL w GitHub Actions na każdym PR
7. **False positives**: oznaczaj false positives, dostosuj queries aby je eliminować
8. **Severity**: klasyfikuj wyniki: Critical, High, Medium, Low, Informational

## Przykłady

```ql
// CodeQL: SQL injection detection (JavaScript)
import javascript
import semmle.javascript.security.dataflow.SqlInjectionQuery

from SqlInjection::Configuration cfg, DataFlow::PathNode source, DataFlow::PathNode sink
where cfg.hasFlowPath(source, sink)
select sink.getNode(), source, sink,
  "This SQL query depends on $@.", source.getNode(), "user-provided value"
```

```ql
// CodeQL: taint tracking configuration
class MyTaintConfig extends TaintTracking::Configuration {
  MyTaintConfig() { this = "MyTaintConfig" }

  override predicate isSource(DataFlow::Node source) {
    // User input sources
    source instanceof RemoteFlowSource
  }

  override predicate isSink(DataFlow::Node sink) {
    // Dangerous operations
    exists(MethodCallExpr call |
      call.getMethodName() = "exec" and
      sink.asExpr() = call.getArgument(0)
    )
  }

  override predicate isSanitizer(DataFlow::Node node) {
    // Validation/escaping functions
    exists(CallExpr call |
      call.getCalleeName() = "sanitize" and
      node.asExpr() = call
    )
  }
}
```

```yaml
# GitHub Actions: CodeQL analysis
- name: Initialize CodeQL
  uses: github/codeql-action/init@v3
  with:
    languages: javascript, python
    queries: security-extended

- name: Perform CodeQL Analysis
  uses: github/codeql-action/analyze@v3
```

## Anty-wzorce
- Uruchamianie CodeQL bez custom queries (tylko domyślne — pomija specyficzne wzorce projektu)
- Ignorowanie wyników CodeQL ("za dużo false positives")
- Brak variant analysis po znalezieniu podatności (jedna znaleziona = prawdopodobnie więcej)
- Taint tracking bez sanitizerów (za dużo false positives)
- Brak CI integration (analiza tylko ręczna, nieregularna)
- Pisanie queries bez testów (query może nie działać poprawnie)
