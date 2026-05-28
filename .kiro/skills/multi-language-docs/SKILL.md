---
name: "Multi-Language Docs"
version: "1.0.0"
description: "Parallel documentation generation, translation memory, terminology consistency, automated review for multilingual documentation"
tags:
  - documentation
  - multilingual
  - translation-memory
  - terminology
  - docs-generation
---

# Multi-Language Docs

## Kiedy używać
Aktywuj ten skill gdy:
- Generating documentation in multiple languages simultaneously
- Setting up translation memory (TM) for consistent terminology
- Maintaining parallel doc versions across languages
- Automating translation review and quality checks
- Building glossaries and terminology databases
- Syncing source docs with translated versions after updates

## Instrukcje

### Parallel Docs Architecture
```
docs/
├── en/                    # source language (single source of truth)
│   ├── getting-started.md
│   ├── api-reference.md
│   └── glossary.md
├── pl/                    # translated versions mirror source structure
│   ├── getting-started.md
│   └── api-reference.md
├── de/
│   └── ...
└── .translation/
    ├── tm.json            # translation memory
    ├── glossary.csv       # term glossary (source → target per language)
    └── status.json        # translation status per file per language
```

### Translation Memory (TM)
```json
{
  "segments": [
    {
      "source": "Click **Save** to apply changes.",
      "translations": {
        "pl": "Kliknij **Zapisz**, aby zastosować zmiany.",
        "de": "Klicken Sie auf **Speichern**, um Änderungen zu übernehmen."
      },
      "context": "ui.buttons",
      "lastUpdated": "2025-01-15"
    }
  ]
}
```

### Terminology Consistency
```csv
term_en,term_pl,term_de,context,do_not_translate
deployment,wdrożenie,Bereitstellung,devops,false
API key,klucz API,API-Schlüssel,auth,false
webhook,webhook,Webhook,integration,true
```

Rules:
- Maintain a glossary CSV — single source of truth for terms
- Flag inconsistencies: same source term translated differently in same doc
- Technical terms (API, SDK, CLI) often stay untranslated
- Brand names are never translated

### Automated Review Checklist
```
1. Structure match: translated doc has same headings as source
2. Link integrity: internal links point to translated versions
3. Code blocks: code samples are NOT translated (comments may be)
4. Placeholder consistency: {variable} placeholders match source
5. Glossary compliance: all glossary terms used consistently
6. Freshness: translated doc updated after source changes
```

### Sync Workflow
```
Source updated → diff against last translated version
  → identify changed paragraphs
  → mark as "needs translation" in status.json
  → translate changed segments (reuse TM for unchanged)
  → review → approve → publish
```

## Przykłady

### Example: Docusaurus i18n setup
```javascript
// docusaurus.config.js
module.exports = {
  i18n: {
    defaultLocale: 'en',
    locales: ['en', 'pl', 'de'],
    localeConfigs: {
      en: { label: 'English' },
      pl: { label: 'Polski' },
      de: { label: 'Deutsch' },
    },
  },
};
// Run: npx docusaurus write-translations --locale pl
```

## Anty-wzorce

1. **Translating code samples**: code stays in English — only translate comments if needed
2. **No single source of truth**: always have one source language, translate from it
3. **Manual copy-paste translation**: use TM and automation — manual is error-prone and slow
4. **Ignoring context**: same word translates differently in different contexts — provide context in TM
5. **No freshness tracking**: source changes but translations stay stale — track sync status per file
6. **Translating URLs/slugs inconsistently**: decide upfront: translate slugs or keep English
