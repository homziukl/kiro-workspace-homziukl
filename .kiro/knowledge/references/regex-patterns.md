# Common Regex Patterns — Quick Reference

## Basics
| Pattern | Matches | Example |
|---------|---------|---------|
| `.` | Any character | `a.c` → "abc", "a1c" |
| `\d` | Digit [0-9] | `\d{3}` → "123" |
| `\w` | Word char [a-zA-Z0-9_] | `\w+` → "hello_1" |
| `\s` | Whitespace | `\s+` → " ", "\t" |
| `^` / `$` | Start / End of line | `^hello$` |
| `\b` | Word boundary | `\bword\b` |

## Quantifiers
| Pattern | Meaning |
|---------|---------|
| `*` | 0 or more |
| `+` | 1 or more |
| `?` | 0 or 1 |
| `{n}` | Exactly n |
| `{n,m}` | Between n and m |
| `{n,}` | n or more |

## Common Recipes
```
# Email
^[\w.+-]+@[\w-]+\.[\w.]+$

# URL
https?://[\w.-]+(?:/[\w./?%&=-]*)?

# IPv4
\b(?:\d{1,3}\.){3}\d{1,3}\b

# ISO Date (YYYY-MM-DD)
\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])

# Phone (international)
\+?\d{1,3}[\s-]?\(?\d{1,4}\)?[\s-]?\d{3,4}[\s-]?\d{3,4}

# UUID
[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}

# Hex Color
#(?:[0-9a-fA-F]{3}){1,2}\b

# Semantic Version
\d+\.\d+\.\d+(?:-[\w.]+)?

# HTML Tag
<(\w+)[^>]*>.*?</\1>

# JSON Key-Value
"(\w+)"\s*:\s*"([^"]*)"
```

## Lookahead / Lookbehind
| Pattern | Type | Example |
|---------|------|---------|
| `(?=...)` | Positive lookahead | `\d+(?= USD)` → "100" in "100 USD" |
| `(?!...)` | Negative lookahead | `\d+(?! USD)` → "100" in "100 EUR" |
| `(?<=...)` | Positive lookbehind | `(?<=\$)\d+` → "100" in "$100" |
| `(?<!...)` | Negative lookbehind | `(?<!\$)\d+` → "100" in "€100" |

## Flags
| Flag | Meaning |
|------|---------|
| `i` | Case insensitive |
| `g` | Global (all matches) |
| `m` | Multiline (^ and $ per line) |
| `s` | Dotall (. matches \n) |
