---
name: "Translation & Localization"
version: "1.0.0"
description: "PL/EN/DE/ES/FR translation, context-aware terminology, cultural adaptation, i18n best practices"
tags:
  - translation
  - localization
  - i18n
  - multilingual
  - cultural-adaptation
---

# Translation & Localization

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik potrzebuje tłumaczenia tekstu (PL↔EN, DE, ES, FR)
- Lokalizacja interfejsu użytkownika (UI strings, error messages)
- Adaptacja treści marketingowej do innego rynku
- Tworzenie plików i18n (JSON, PO, XLIFF)
- Przegląd tłumaczeń pod kątem kontekstu i naturalności

## Instrukcje

### Translation Quality Principles
1. **Context over literal**: translate meaning, not words
   - EN: "It's raining cats and dogs" → PL: "Leje jak z cebra" (NOT "Pada kotami i psami")
2. **Register matching**: formal text stays formal, casual stays casual
3. **Terminology consistency**: same term = same translation throughout the project
4. **Cultural adaptation**: dates, currencies, units, humor, idioms
5. **Natural flow**: the translation should read as if originally written in the target language

### Supported Language Pairs
- **PL ↔ EN**: Polish-English (primary, highest quality)
- **PL ↔ DE**: Polish-German (business, technical)
- **EN ↔ ES**: English-Spanish (Latin American and European variants)
- **EN ↔ FR**: English-French (European French)
- **EN ↔ DE**: English-German

### UI String Translation Rules
- Keep strings short — UI space is limited
- Preserve placeholders: `{name}`, `{{count}}`, `%s` — never translate these
- Account for text expansion: German is ~30% longer than English
- Use gender-neutral language where possible
- Translate button labels as actions: "Save" → "Zapisz" (not "Zapisywanie")

### i18n File Formats

#### JSON (React, Next.js, Vue)
```json
{
  "common": {
    "save": "Zapisz",
    "cancel": "Anuluj",
    "delete": "Usuń",
    "confirm": "Czy na pewno chcesz {{action}}?"
  },
  "errors": {
    "required": "To pole jest wymagane",
    "email": "Podaj prawidłowy adres email",
    "minLength": "Minimum {{min}} znaków"
  }
}
```

#### PO (Python/Django, gettext)
```po
msgid "Save changes"
msgstr "Zapisz zmiany"

msgid "Are you sure you want to delete {name}?"
msgstr "Czy na pewno chcesz usunąć {name}?"
```

### Cultural Adaptation Checklist
- [ ] Date format: US (MM/DD/YYYY) vs EU (DD.MM.YYYY) vs ISO (YYYY-MM-DD)
- [ ] Number format: US (1,000.50) vs EU (1.000,50) vs PL (1 000,50)
- [ ] Currency: symbol position, decimal places ($100.00 vs 100,00 zł)
- [ ] Units: metric vs imperial (km vs miles, kg vs lbs)
- [ ] Address format: varies by country (ZIP position, state/province)
- [ ] Name order: Western (First Last) vs Eastern (Last First)
- [ ] Colors: cultural meanings differ (white = purity in West, mourning in East)
- [ ] Images: hand gestures, symbols, people — check cultural sensitivity

### Terminology Management
Maintain a glossary for consistent translations:
```
| English          | Polish           | German           | Context              |
|-----------------|------------------|------------------|----------------------|
| Dashboard       | Panel główny     | Dashboard        | Main app screen      |
| Deploy          | Wdrożyć          | Bereitstellen    | Release to production|
| Pull request    | Pull request     | Pull Request     | Keep English (tech)  |
| Sprint          | Sprint           | Sprint           | Keep English (Agile) |
| Stakeholder     | Interesariusz    | Stakeholder      | Business context     |
```

### Technical Terms Policy
- Keep English for universally understood tech terms: API, URL, HTTP, JSON, Git
- Translate when a natural equivalent exists: "database" → "baza danych"
- When in doubt, use English term with Polish explanation on first use

## Przykłady

### Example: Marketing copy adaptation
```
EN: "Ship faster. Break less. Sleep better."
PL: "Wdrażaj szybciej. Psuj mniej. Śpij spokojnie."
DE: "Schneller liefern. Weniger kaputt machen. Besser schlafen."
ES: "Despliega más rápido. Rompe menos. Duerme mejor."
```

### Example: Error message translation
```
EN: "Something went wrong. Please try again or contact support."
PL: "Coś poszło nie tak. Spróbuj ponownie lub skontaktuj się z pomocą techniczną."
DE: "Etwas ist schiefgelaufen. Bitte versuchen Sie es erneut oder kontaktieren Sie den Support."
```

## Anty-wzorce

1. **Literal translation**: word-for-word translation that sounds unnatural
2. **Inconsistent terminology**: translating "deploy" as "wdrożyć" in one place and "deployować" in another
3. **Ignoring context**: translating "Save" (button) the same as "Save" (noun/concept)
4. **Hardcoded strings**: embedding text in code instead of using i18n keys
5. **Forgetting plurals**: Polish has 3 plural forms (1, 2-4, 5+), not just singular/plural
6. **Machine translation without review**: always review automated translations for context
7. **Ignoring text expansion**: German text is ~30% longer — UI may break
