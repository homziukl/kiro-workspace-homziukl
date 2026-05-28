---
name: "Locale Testing"
version: "1.0.0"
description: "Pseudo-localization, string length testing, encoding validation, locale edge cases, RTL testing, date/number format verification"
tags:
  - locale-testing
  - pseudo-localization
  - encoding
  - i18n-testing
  - rtl-testing
---

# Locale Testing

## Kiedy używać
Aktywuj ten skill gdy:
- Validating i18n implementation before sending to translators
- Running pseudo-localization to detect hardcoded strings
- Testing string expansion/contraction across languages
- Verifying encoding (UTF-8, special characters, emoji)
- Testing RTL layout rendering
- Validating date, number, and currency formatting per locale
- Checking locale edge cases (Turkish İ/i, German ß, CJK characters)

## Instrukcje

### Pseudo-Localization
```
Purpose: detect untranslated strings without actual translations

Technique: transform English text to look "foreign" while remaining readable
  "Hello World" → "[Ħëľľö Ŵöŕľð]"  (accented + brackets)

Tools:
  - pseudo-localization npm package
  - i18next pseudo plugin
  - Custom regex: replace vowels with accented versions

What it catches:
  ✓ Hardcoded strings (not going through i18n)
  ✓ Concatenated strings (partial translation)
  ✓ Strings in images or CSS
  ✓ Strings from third-party libraries
```

### String Length Testing
```
Language expansion factors (vs English):
  German: +30%    Finnish: +30-40%
  French: +20%    Japanese: -30% (but wider chars)
  Spanish: +25%   Chinese: -50% (but wider chars)
  Russian: +20%   Arabic: +25% (RTL)

Test approach:
  1. Generate "long" pseudo-locale: pad all strings by 40%
  2. Check UI for: truncation, overflow, broken layouts
  3. Test with real long translations (German is good benchmark)
  4. Verify ellipsis (...) and tooltip for truncated text
```

### Encoding Validation
```
Test characters per category:
  Latin extended: ñ, ü, ø, ß, ą, ę, ć, ź, ż
  Cyrillic: Привет мир
  CJK: 你好世界 / こんにちは
  Arabic: مرحبا بالعالم
  Emoji: 👋🌍 (multi-byte, ZWJ sequences)
  Special: "quotes" vs „quotes" vs «quotes»

Edge cases:
  Turkish İ/i: "İstanbul".toLowerCase() !== "istanbul" in Turkish locale
  German ß: "straße".toUpperCase() === "STRASSE"
  Sorting: locale-aware collation (Intl.Collator)
```

### Locale Edge Cases Checklist
```
Dates:
  US: MM/DD/YYYY    EU: DD.MM.YYYY    ISO: YYYY-MM-DD
  First day of week: Sunday (US) vs Monday (EU/ISO)

Numbers:
  US: 1,234.56    DE: 1.234,56    FR: 1 234,56

Currency:
  US: $1,234.56   PL: 1 234,56 zł   JP: ¥1,234

Phone numbers: +1 (555) 123-4567 vs +48 123 456 789
Addresses: street/city/state/zip order varies by country
Names: first-last vs last-first (East Asian)
```

## Przykłady

### Example: Pseudo-localization test script
```typescript
import { pseudoLocalize } from './pseudo';

describe('i18n completeness', () => {
  it('all visible text goes through i18n', () => {
    // Enable pseudo-locale
    i18n.changeLanguage('pseudo');
    render(<App />);
    // All visible text should have pseudo markers [Ħëľľö]
    const allText = screen.getAllByText(/[^\[Ħ-ŵ\]]/);
    expect(allText).toHaveLength(0); // no un-pseudo-localized text
  });
});
```

## Anty-wzorce

1. **Testing only in English**: always test with at least pseudo-locale and one real translation
2. **Skipping RTL testing**: Arabic/Hebrew layouts break if not tested — use `dir="rtl"` in tests
3. **Hardcoded date formats**: never use `toLocaleDateString()` without explicit locale parameter
4. **Assuming ASCII**: validate all text inputs accept Unicode — names, addresses, search queries
5. **No visual regression for i18n**: translated UI may break layouts — add visual tests per locale
6. **Ignoring pluralization rules**: test with 0, 1, 2, 5, 21 — different languages have different plural forms
