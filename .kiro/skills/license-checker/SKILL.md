---
name: "License Checker"
version: "1.0.0"
description: "OSS license compatibility (MIT, Apache, GPL, LGPL, AGPL), dependency scanning, compliance reporting"
tags:
  - license
  - open-source
  - compliance
  - dependencies
  - legal
  - oss
---

# License Checker

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik dodaje nową zależność open-source do projektu
- Potrzebna jest analiza kompatybilności licencji w projekcie
- Tworzenie raportu compliance dla audytu lub release
- Pytania o to, czy można użyć biblioteki X w projekcie komercyjnym
- Skanowanie drzewa zależności pod kątem licencji

## Instrukcje

### License Compatibility Matrix
```
Your Project License → Can use dependencies with:

MIT (permissive):
  ✅ MIT, BSD, ISC, Apache-2.0, Unlicense, CC0
  ✅ LGPL (dynamic linking only)
  ⚠️ GPL — your project must become GPL
  ❌ AGPL — your project must become AGPL (even SaaS)

Apache-2.0 (permissive + patent):
  ✅ MIT, BSD, ISC, Apache-2.0, Unlicense
  ✅ LGPL (dynamic linking only)
  ⚠️ GPL-3.0 — compatible, but project becomes GPL-3.0
  ❌ GPL-2.0-only — incompatible with Apache-2.0
  ❌ AGPL — your project must become AGPL

GPL-3.0 (copyleft):
  ✅ MIT, BSD, ISC, Apache-2.0, LGPL, GPL-3.0
  ❌ GPL-2.0-only (without "or later")
  ❌ Proprietary dependencies

AGPL-3.0 (network copyleft):
  ✅ Everything GPL-3.0 can use
  ⚠️ Network use triggers copyleft (SaaS must share source)

Proprietary/Commercial:
  ✅ MIT, BSD, ISC, Apache-2.0, Unlicense, CC0
  ✅ LGPL (dynamic linking only, must allow re-linking)
  ❌ GPL — cannot use in proprietary software
  ❌ AGPL — cannot use in proprietary software or SaaS
```

### License Risk Levels
- **Safe** (green): MIT, BSD-2, BSD-3, ISC, Apache-2.0, Unlicense, CC0, 0BSD
- **Caution** (yellow): LGPL-2.1, LGPL-3.0, MPL-2.0, EPL-2.0, CDDL
- **Copyleft** (red): GPL-2.0, GPL-3.0, AGPL-3.0, SSPL, BSL
- **Unknown** (gray): no license file, custom license, NOASSERTION

### Dependency Scanning Commands
```bash
# Node.js
npx license-checker --summary
npx license-checker --failOn "GPL-3.0;AGPL-3.0"

# Python
pip-licenses --format=table
pip-licenses --fail-on="GPL-3.0"

# Go
go-licenses check ./...

# Rust
cargo deny check licenses

# Multi-language
syft . -o spdx-json > sbom.json  # Generate SBOM
```

### Compliance Report Template
```markdown
## License Compliance Report — [Project Name]
Date: [Date] | Scanned: [X] dependencies

### Summary
| License Type | Count | Risk Level |
|-------------|-------|------------|
| MIT         | 45    | Safe       |
| Apache-2.0  | 12    | Safe       |
| ISC         | 8     | Safe       |
| BSD-3       | 5     | Safe       |
| LGPL-2.1    | 2     | Caution    |
| Unknown     | 1     | Review     |

### Action Items
1. [Package X] — no license file found → contact maintainer or replace
2. [Package Y] — LGPL-2.1 → verify dynamic linking only
```

### LGPL Special Rules
LGPL allows use in proprietary software IF:
- You link dynamically (not statically) to the LGPL library
- You allow users to re-link with modified versions of the LGPL library
- You provide the LGPL library source code (or link to it)
- You include the LGPL license text in your distribution

### Attribution Requirements by License
- **MIT**: include copyright notice and license text
- **Apache-2.0**: include copyright notice, license text, NOTICE file, state changes
- **BSD-3**: include copyright notice and license text, don't use author name for endorsement
- **LGPL**: include license text, provide library source, allow re-linking
- **GPL**: share entire project source code under GPL

## Przykłady

### Example: Checking a new dependency
```
Q: "Can I use [library] (GPL-3.0) in my commercial SaaS?"

A: No. GPL-3.0 requires that any software incorporating GPL code
must also be released under GPL-3.0 with full source code.
For a commercial SaaS, this means you'd need to open-source
your entire application.

Alternatives:
1. Find an MIT/Apache-2.0 licensed alternative
2. Use the library as a separate service (process boundary)
3. Contact the author about dual licensing
```

## Anty-wzorce

1. **Ignoring transitive dependencies**: your direct dep is MIT but it depends on GPL code
2. **"It's on GitHub so it's free"**: no license = all rights reserved (not open source)
3. **Copy-pasting code without license**: copying a function from a GPL project makes your file GPL
4. **LGPL static linking**: statically linking LGPL in proprietary code violates the license
5. **No attribution**: MIT/Apache require copyright notice — include THIRD_PARTY_LICENSES file
6. **Assuming "free" means "no obligations"**: every OSS license has conditions
