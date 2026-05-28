---
name: "i18n Patterns"
version: "1.0.0"
description: "Internationalization patterns: react-intl, i18next, vue-i18n, gettext, ICU message format, pluralization, RTL support, locale formatting"
tags:
  - i18n
  - internationalization
  - localization
  - react-intl
  - i18next
  - vue-i18n
  - gettext
  - icu
  - pluralization
  - rtl
---

# i18n Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Setting up internationalization in a web or mobile app
- Choosing an i18n library (react-intl, i18next, vue-i18n, gettext)
- Implementing ICU message format for complex pluralization and gender
- Adding RTL (right-to-left) language support (Arabic, Hebrew)
- Formatting dates, numbers, currencies per locale
- Organizing translation files and key naming conventions
- Implementing language switching and locale detection

## Instrukcje

### Library Selection
```
react-intl (FormatJS):
  Best for: React apps, ICU message syntax, strong TypeScript support
  Setup: <IntlProvider locale={locale} messages={messages}>
  Format: {count, plural, one {# item} other {# items}}

i18next + react-i18next:
  Best for: Framework-agnostic, plugin ecosystem, namespaces
  Setup: i18next.init({ lng, resources, ns })
  Format: {{count}} item_plural / interpolation + nesting

vue-i18n:
  Best for: Vue 3 apps, Composition API, SFC <i18n> blocks
  Setup: createI18n({ locale, messages })

gettext (Python/PHP/C):
  Best for: Server-side, established projects, .po/.mo files
  Tools: xgettext, msgfmt, Poedit
```

### ICU Message Format
```
Simple: "Hello, {name}!"
Plural: "{count, plural, =0 {No items} one {# item} other {# items}}"
Select: "{gender, select, male {He} female {She} other {They}} liked this"
Nested: "{count, plural, one {# new {gender, select, male {guy} female {girl} other {person}}} other {# new people}}"
Date: "Last login: {date, date, medium}"
Number: "Price: {price, number, ::currency/USD}"
```

### Translation File Organization
```
locales/
├── en/
│   ├── common.json      # shared strings (buttons, labels)
│   ├── auth.json         # login, register, password
│   ├── dashboard.json    # dashboard-specific
│   └── errors.json       # error messages
├── pl/
│   ├── common.json
│   └── ...
└── de/
    └── ...

Key naming: namespace.section.element
  "auth.login.title": "Sign In"
  "auth.login.submit": "Log In"
  "errors.network.timeout": "Request timed out"
```

### RTL Support
```css
/* Use logical properties instead of physical */
/* BAD */  margin-left: 16px;
/* GOOD */ margin-inline-start: 16px;

/* BAD */  text-align: left;
/* GOOD */ text-align: start;

/* BAD */  padding-right: 8px;
/* GOOD */ padding-inline-end: 8px;

/* Set direction on html element */
<html dir="rtl" lang="ar">

/* CSS for RTL-specific overrides */
[dir="rtl"] .icon-arrow { transform: scaleX(-1); }
```

### Locale-Aware Formatting
```typescript
// Dates
new Intl.DateTimeFormat('de-DE', { dateStyle: 'long' }).format(date);
// → "15. Januar 2025"

// Numbers
new Intl.NumberFormat('pl-PL', { style: 'currency', currency: 'PLN' }).format(1234.5);
// → "1 234,50 zł"

// Relative time
new Intl.RelativeTimeFormat('en', { numeric: 'auto' }).format(-1, 'day');
// → "yesterday"

// Lists
new Intl.ListFormat('en', { type: 'conjunction' }).format(['A', 'B', 'C']);
// → "A, B, and C"
```

## Przykłady

### Example: React + i18next setup
```typescript
// i18n.ts
import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import LanguageDetector from 'i18next-browser-languagedetector';
import Backend from 'i18next-http-backend';

i18n
  .use(Backend)           // lazy-load translations from /locales
  .use(LanguageDetector)  // detect user language
  .use(initReactI18next)
  .init({
    fallbackLng: 'en',
    ns: ['common', 'auth'],
    defaultNS: 'common',
    interpolation: { escapeValue: false },
  });

// Component usage
function Welcome() {
  const { t } = useTranslation();
  return <h1>{t('welcome.title', { name: 'Jan' })}</h1>;
}
```

## Anty-wzorce

1. **Hardcoded strings**: never embed user-visible text directly — always use translation keys
2. **Concatenating translated strings**: `t('hello') + ' ' + name` breaks in languages with different word order — use interpolation `t('hello', { name })`
3. **Assuming English pluralization**: many languages have 2-6 plural forms — use ICU plural or library plural support
4. **Ignoring text expansion**: German text is ~30% longer than English — design UI with flexible layouts
5. **Storing locale in code**: detect from browser/user preference, allow override, persist choice
6. **No fallback language**: always set `fallbackLng` — missing translations should fall back gracefully
7. **Translating technical terms**: API names, error codes, brand names should not be translated
