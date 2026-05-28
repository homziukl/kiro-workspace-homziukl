---
name: "PDF Processing"
version: "1.0.0"
description: "Extract text, tables, metadata from PDFs. Merge, split, annotate PDF files"
tags:
  - documents
  - pdf
  - extraction
---

# PDF Processing

## Kiedy używać
- Ekstrakcja tekstu i tabel z PDF
- Merge wielu PDF w jeden
- Dodawanie adnotacji i watermarków
- Konwersja PDF → tekst/Markdown

## Instrukcje
1. Ekstrakcja tekstu: `PyPDF2`, `pdfplumber` (Python), `pdf-parse` (Node.js)
2. Tabele: `pdfplumber` lub `camelot` dla structured tables
3. OCR: `pytesseract` + `pdf2image` dla skanowanych PDF
4. Merge/Split: `PyPDF2.PdfMerger` lub `pdftk`
5. Metadata: `PyPDF2.PdfReader().metadata`
6. Annotacje: `reportlab` dla tworzenia, `fitz` (PyMuPDF) dla edycji

## Przykłady
```python
import pdfplumber
with pdfplumber.open('document.pdf') as pdf:
    for page in pdf.pages:
        text = page.extract_text()
        tables = page.extract_tables()
```

## Anty-wzorce
- Parsowanie PDF jako tekst bez uwzględnienia layoutu
- Ignorowanie OCR dla skanowanych dokumentów
- Brak obsługi encrypted/password-protected PDF
