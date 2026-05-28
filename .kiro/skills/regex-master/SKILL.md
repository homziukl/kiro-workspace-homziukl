---
name: "Regex Master"
version: "1.0.0"
description: "Lookahead/lookbehind, named groups, backreferences, atomic groups, performance, cross-language, common recipes"
tags:
  - regex
  - regular-expressions
  - pattern-matching
  - text-parsing
  - lookahead
  - lookbehind
---

# Regex Master

## Kiedy używać
Aktywuj ten skill gdy:
- Writing complex regex patterns (lookahead, lookbehind, named groups)
- Optimizing regex performance (avoiding catastrophic backtracking)
- Porting regex between languages (JS, Python, Go, Java differences)
- Parsing structured text (logs, CSV, URLs, emails)
- Validating input formats (phone, email, date, IP)
- Debugging regex that doesn't match as expected

## Instrukcje

### Advanced Constructs
```
Named groups:
  (?<year>\d{4})-(?<month>\d{2})-(?<day>\d{2})
  Access: match.groups.year (JS), match.group('year') (Python)

Lookahead (positive): match X followed by Y (without consuming Y)
  \d+(?= USD)     → matches "100" in "100 USD" but not "100 EUR"

Lookahead (negative): match X NOT followed by Y
  \d+(?! USD)     → matches "100" in "100 EUR" but not "100 USD"

Lookbehind (positive): match X preceded by Y
  (?<=\$)\d+      → matches "100" in "$100" but not "€100"

Lookbehind (negative): match X NOT preceded by Y
  (?<!\$)\d+      → matches "100" in "€100" but not "$100"

Backreferences:
  (\w+)\s+\1      → matches "the the" (repeated word)
  Named: (?<word>\w+)\s+\k<word>

Non-capturing group:
  (?:https?|ftp)://  → groups without capturing

Atomic group (prevent backtracking):
  (?>pattern)     → once matched, never backtracks into it
  JS alternative: possessive quantifiers not supported, use specific patterns
```

### Cross-Language Differences
```
Feature          | JS        | Python    | Go        | Java
Lookbehind       | ✓ (ES2018)| ✓         | ✗         | ✓
Named groups     | (?<n>)    | (?P<n>)   | (?P<n>)   | (?<n>)
Unicode property | \p{L}     | \p{L} (re)| \p{L}     | \p{L}
Atomic groups    | ✗         | ✗ (3.11+) | ✗         | (?>)
Flags inline     | (?i)      | (?i)      | (?i)      | (?i)
Multiline ^$     | /m flag   | re.M      | (?m)      | (?m)
Dotall (. = \n)  | /s flag   | re.S      | (?s)      | (?s)
```

### Performance Optimization
```
Catastrophic backtracking:
  BAD:  (a+)+b     → exponential on "aaaaaaaaac"
  GOOD: a+b        → linear

Rules:
  1. Avoid nested quantifiers: (a+)+ → a+
  2. Use possessive quantifiers where available: a++ instead of a+
  3. Use atomic groups to prevent backtracking
  4. Anchor patterns: ^..$ when matching full string
  5. Be specific: [a-z]+ instead of .+
  6. Use character classes: [aeiou] instead of (a|e|i|o|u)
  7. Fail fast: put most likely failing condition first in alternation

Testing: use regex101.com — shows step count and backtracking
```

### Common Recipes
```
Email (simplified):   ^[\w.+-]+@[\w-]+\.[\w.]+$
URL:                  https?://[\w.-]+(?:/[\w./?%&=-]*)?
IPv4:                 \b(?:\d{1,3}\.){3}\d{1,3}\b
ISO date:             \d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])
Semantic version:     \d+\.\d+\.\d+(?:-[\w.]+)?(?:\+[\w.]+)?
UUID:                 [0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}
Phone (intl):         \+\d{1,3}[\s-]?\d{3,14}
Hex color:            #(?:[0-9a-fA-F]{3}){1,2}\b
Password strength:    ^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&]).{8,}$
```

## Przykłady

### Example: Log parsing with named groups
```python
import re
pattern = r'(?P<ip>[\d.]+) - - \[(?P<date>[^\]]+)\] "(?P<method>\w+) (?P<path>\S+) HTTP/[\d.]+" (?P<status>\d+) (?P<size>\d+)'
match = re.match(pattern, log_line)
if match:
    print(f"IP: {match.group('ip')}, Status: {match.group('status')}")
```

## Anty-wzorce

1. **Regex for HTML parsing**: use a proper HTML parser (cheerio, BeautifulSoup) — regex can't handle nested tags
2. **Overly complex single regex**: break into multiple simpler patterns — readability matters
3. **No anchoring**: forgetting ^ and $ leads to partial matches — anchor when matching full strings
4. **Nested quantifiers**: `(a+)+` causes catastrophic backtracking — flatten or use atomic groups
5. **Using regex for everything**: simple string methods (includes, startsWith, split) are faster and clearer
6. **No comments on complex regex**: use verbose mode (`re.X` in Python, `(?x)` inline) to add comments
7. **Validating email with complex regex**: use a simple check + send verification email — RFC 5322 regex is 6000+ chars
