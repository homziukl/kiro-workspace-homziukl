---
inclusion: auto
description: "Trail of Bits: CodeQL, Semgrep, variant analysis, supply chain security"
globs:
  - "**/*.ts"
  - "**/*.js"
  - "**/*.py"
  - "**/*.java"
  - "**/*.go"
---

# Security Advanced — zaawansowane bezpieczeństwo (Trail of Bits)

## CodeQL Patterns
- Taint tracking — śledź przepływ danych od źródła (user input) do ujścia (SQL, file write, exec)
- Data flow analysis — identyfikuj wszystkie ścieżki danych przez aplikację
- Custom queries — pisz zapytania CodeQL specyficzne dla wzorców projektu
- Variant analysis — po znalezieniu podatności szukaj wariantów w całym codebase
- Security queries: CWE-79 (XSS), CWE-89 (SQLi), CWE-78 (OS Command Injection)

## Semgrep Rules
- Custom rules w YAML: pattern, pattern-not, pattern-inside, metavariables
- Autofix: automatyczne naprawy dla prostych problemów
- CI integration: `semgrep ci` w pipeline
- Rule testing: `semgrep --test` z test cases
- Registry: semgrep.dev/r dla gotowych reguł

## Variant Analysis
- Po znalezieniu buga: szukaj podobnych wzorców w całym codebase
- Pattern matching: identyfikuj warianty tego samego problemu
- Cross-file analysis: podatność może być rozłożona na wiele plików
- Historical analysis: sprawdź czy podobne bugi były naprawiane wcześniej

## Differential Code Review
- Porównuj zmiany z perspektywy bezpieczeństwa
- Identyfikuj nowe attack surfaces wprowadzone przez zmianę
- Sprawdź czy zmiana nie osłabia istniejących zabezpieczeń
- Weryfikuj że nowy kod nie wprowadza regression w security

## Supply Chain Security
- Dependency pinning: lockfile z hashami
- Typosquatting: sprawdzaj nazwy pakietów (lodash vs lodahs)
- License audit: monitoruj licencje (GPL contamination)
- SBOM generation: `syft`, `cyclonedx-cli`
- Vulnerability scanning: `npm audit`, `pip-audit`, `govulncheck`

## Fix Verification
- Po naprawie: weryfikuj kompletność fix
- Regression testing: upewnij się że fix nie łamie niczego
- Variant coverage: sprawdź czy fix pokrywa wszystkie warianty
- Proof of fix: napisz test który failuje bez fix i przechodzi z fix
