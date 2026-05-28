---
trigger: manual
command: "#regex"
description: "Regex pattern explanation, testing, optimization — interactive regex helper"
globs: []
---

# Regex Helper

## Activation
User types `#regex` to get interactive regex help.

## Step 1: Mode Selection
Ask the user what they need:
1. **Explain** — paste a regex, get a plain-English explanation
2. **Build** — describe what you want to match, get a regex
3. **Test** — provide regex + test strings, see matches
4. **Optimize** — paste a regex, get performance improvements
5. **Port** — convert regex between languages (JS ↔ Python ↔ Go ↔ Java)

## Step 2: Explain Mode
When user pastes a regex:
- Break down each component with plain-English description
- Show what each group captures
- Identify potential issues (backtracking, edge cases)
- Provide example matches and non-matches

Format:
```
Pattern: ^(?P<year>\d{4})-(?P<month>0[1-9]|1[0-2])-(?P<day>[0-2]\d|3[01])$

Breakdown:
  ^                    → start of string
  (?P<year>\d{4})      → named group "year": exactly 4 digits
  -                    → literal hyphen
  (?P<month>0[1-9]|1[0-2]) → named group "month": 01-12
  -                    → literal hyphen
  (?P<day>[0-2]\d|3[01])   → named group "day": 01-31
  $                    → end of string

Matches: "2025-01-15", "2024-12-31"
Does NOT match: "2025-13-01", "25-01-15", "2025/01/15"
```

## Step 3: Build Mode
When user describes what to match:
- Ask clarifying questions if ambiguous
- Provide the regex with explanation
- Show test cases (matches and non-matches)
- Offer variants (strict vs lenient)

## Step 4: Test Mode
When user provides regex + test strings:
- Show which strings match and which don't
- Highlight captured groups
- Show match positions

## Step 5: Optimize Mode
When user pastes a regex:
- Check for catastrophic backtracking risks
- Suggest more specific character classes
- Recommend anchoring if appropriate
- Estimate step count for typical inputs

## Step 6: Port Mode
When user wants to convert between languages:
- Identify language-specific features used
- Convert syntax (named groups, flags, lookbehind support)
- Warn about unsupported features in target language
- Provide equivalent code snippet in target language

## Common Recipes (Quick Reference)
- Email: `^[\w.+-]+@[\w-]+\.[\w.]+$`
- URL: `https?://[\w.-]+(?:/[\w./?%&=-]*)?`
- IPv4: `\b(?:\d{1,3}\.){3}\d{1,3}\b`
- ISO date: `\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])`
- Phone: `\+?\d{1,3}[\s-]?\(?\d{1,4}\)?[\s-]?\d{3,4}[\s-]?\d{3,4}`
- UUID: `[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}`
