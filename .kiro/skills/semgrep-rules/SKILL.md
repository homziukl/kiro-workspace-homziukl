---
name: "Semgrep Rules"
version: "1.0.0"
description: "Custom rule writing, pattern matching, autofix rules, CI integration, rule testing"
tags:
  - semgrep
  - security
  - static-analysis
  - pattern-matching
  - autofix
---

# Semgrep Rules

## Kiedy używać
Przy tworzeniu custom reguł statycznej analizy z Semgrep. Aktywuj ten skill gdy:
- Chcesz wykrywać specyficzne wzorce kodu (security, quality, conventions)
- Piszesz custom rules w formacie YAML
- Konfigurujesz autofix dla prostych problemów
- Integrujesz Semgrep z CI/CD pipeline
- Testujesz reguły na znanych podatnych i bezpiecznych przykładach

## Instrukcje
1. **Pattern matching**: używaj `pattern`, `pattern-not`, `pattern-either`, `pattern-inside` do precyzyjnego dopasowania
2. **Metavariables**: `$VAR` dla dowolnego wyrażenia, `$...ARGS` dla wielu argumentów
3. **Autofix**: dodaj `fix` z szablonem naprawy dla prostych problemów
4. **Testing**: każda reguła powinna mieć test file z komentarzami `// ruleid:` i `// ok:`
5. **Severity**: ERROR (must fix), WARNING (should fix), INFO (informational)
6. **Message**: czytelny komunikat z wyjaśnieniem problemu i sugestią naprawy
7. **CI integration**: `semgrep ci` w pipeline, `--config auto` dla domyślnych reguł + custom
8. **Rule organization**: grupuj reguły po domenie w osobnych plikach YAML

## Przykłady

```yaml
# Custom Semgrep rule: detect hardcoded secrets
rules:
  - id: hardcoded-api-key
    patterns:
      - pattern: |
          $KEY = "..."
      - metavariable-regex:
          metavariable: $KEY
          regex: (api_key|apiKey|API_KEY|secret|token|password)
      - pattern-not: |
          $KEY = ""
    message: >
      Hardcoded secret detected in $KEY.
      Use environment variables instead: process.env.$KEY
    severity: ERROR
    languages: [javascript, typescript]
    fix: |
      $KEY = process.env.$KEY
```

```yaml
# Rule with autofix: replace console.log
rules:
  - id: no-console-log
    pattern: console.log(...)
    message: "Use structured logger instead of console.log"
    severity: WARNING
    languages: [javascript, typescript]
    fix: logger.info(...)
```

```javascript
// Test file for hardcoded-api-key rule
// ruleid: hardcoded-api-key
const apiKey = "sk-1234567890abcdef";

// ok: hardcoded-api-key
const apiKey = process.env.API_KEY;

// ok: hardcoded-api-key
const apiKey = "";
```

```bash
# CI integration
semgrep ci --config .semgrep/ --config auto --json --output results.json
```

## Anty-wzorce
- Reguły bez testów (nie wiadomo czy działają poprawnie)
- Zbyt szerokie patterns (za dużo false positives)
- Brak `pattern-not` do wykluczania poprawnych wzorców
- Autofix bez testowania (może generować niepoprawny kod)
- Severity ERROR na wszystkim (alert fatigue)
- Brak message z wyjaśnieniem i sugestią naprawy
