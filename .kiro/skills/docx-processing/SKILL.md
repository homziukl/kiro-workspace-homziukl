---
name: "DOCX Processing"
version: "1.0.0"
description: "Create, edit, analyze Word documents with tracked changes, comments, and formatting"
tags:
  - documents
  - word
  - docx
  - office
---

# DOCX Processing

## Kiedy używać
- Generowanie raportów w formacie Word
- Ekstrakcja tekstu z dokumentów .docx
- Automatyczne tworzenie dokumentacji projektowej
- Konwersja Markdown → DOCX

## Instrukcje
1. Użyj biblioteki `python-docx` (Python) lub `docx` (Node.js)
2. Struktura dokumentu: paragraphs, tables, headers, footers, images
3. Tracked changes: dodawaj komentarze i śledzenie zmian
4. Formatowanie: style, fonty, kolory, wyrównanie
5. Templates: używaj szablonów .docx jako bazy
6. Export: generuj PDF z DOCX przez LibreOffice CLI

## Przykłady
```python
from docx import Document
doc = Document()
doc.add_heading('Report Title', 0)
doc.add_paragraph('Content here...')
table = doc.add_table(rows=3, cols=3)
doc.save('report.docx')
```

## Anty-wzorce
- Generowanie DOCX ręcznie (XML) zamiast biblioteki
- Brak szablonów — każdy dokument od zera
- Ignorowanie accessibility (alt text na obrazkach)
