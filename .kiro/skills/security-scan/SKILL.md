---
name: "Security Scan"
version: "1.0.0"
description: "Comprehensive security audit, secrets detection, permission auditing, MCP risk profiling"
tags:
  - security
  - audit
  - secrets-detection
  - permissions
  - supply-chain
---

# Security Scan

## Kiedy używać
Przy kompleksowym audycie bezpieczeństwa. Aktywuj ten skill gdy:
- Chcesz przeprowadzić pełny security audit konfiguracji
- Szukasz wycieków secrets w kodzie i historii git
- Audytujesz uprawnienia agentów i hooks
- Oceniasz ryzyko serwerów MCP
- Sprawdzasz bezpieczeństwo supply chain (dependencies)

## Instrukcje
1. **Secrets detection**: skanuj kod pod kątem 14 wzorców: API keys (sk-, ghp_, AKIA), tokeny, hasła, connection stringi, private keys
2. **Git history**: sprawdź historię git pod kątem commitów z secrets (`git log -p | grep -i "password\|secret\|token"`)
3. **Permission audit**: sprawdź uprawnienia agentów (tools: terminal = high risk), hooks (preToolUse = can modify behavior)
4. **MCP risk profiling**: oceń ryzyko każdego MCP server (filesystem = high, memory = low, external API = medium)
5. **Dependency audit**: `npm audit`, `pip-audit`, `go vuln check` — sprawdź znane podatności
6. **Hook injection**: sprawdź czy hooks nie mogą być wykorzystane do wstrzyknięcia złośliwego kodu
7. **Configuration review**: sprawdź .env w .gitignore, HTTPS enforcement, CORS config, CSP headers
8. **Report**: wygeneruj raport z severity levels i action items

## Przykłady

```markdown
# Security Scan Report — 2024-12-15

## Secrets Detection
- ✅ No hardcoded secrets found in current codebase
- ⚠️ Found potential secret in git history: commit abc123 (api_key in config.js)
  - Action: rotate key, use git-filter-repo to remove from history

## Permission Audit
- ⚠️ Agent `build-error-resolver` has terminal access — can execute arbitrary commands
  - Risk: MEDIUM (needed for build fixes, but monitor usage)
- ✅ Agent `code-reviewer` has read-only access — safe

## MCP Risk Profile
- 🔴 filesystem: HIGH — full read/write access to workspace
- 🟡 github: MEDIUM — requires GITHUB_TOKEN, can access repos
- 🟢 memory: LOW — ephemeral, no persistent access
- 🟢 sequential-thinking: LOW — no external access

## Dependency Audit
- ❌ lodash@4.17.20: prototype pollution (CVE-2021-23337) — update to 4.17.21
- ✅ All other dependencies: no known vulnerabilities
```

```bash
# Secrets scanning patterns
API_KEY_PATTERNS=(
  "sk-[a-zA-Z0-9]{20,}"          # OpenAI
  "ghp_[a-zA-Z0-9]{36}"          # GitHub PAT
  "AKIA[A-Z0-9]{16}"             # AWS Access Key
  "-----BEGIN.*PRIVATE KEY-----"  # Private keys
  "mongodb\+srv://.*:.*@"        # MongoDB connection string
  "postgres://.*:.*@"            # PostgreSQL connection string
)
```

## Anty-wzorce
- Skanowanie tylko bieżącego kodu bez historii git (secrets mogą być w starych commitach)
- Ignorowanie wyników dependency audit ("to tylko low severity")
- Brak oceny ryzyka MCP servers (blind trust)
- Audit bez action items (zidentyfikowane problemy bez planu naprawy)
- Jednorazowy audit zamiast regularnego (security degraduje z czasem)
- Brak rotacji secrets po wykryciu wycieku
