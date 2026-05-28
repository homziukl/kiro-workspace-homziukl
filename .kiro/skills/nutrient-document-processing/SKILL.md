---
name: "Nutrient Document Processing"
version: "1.0.0"
description: "Document processing with APIs (PDF, OCR, conversion)"
tags:
  - pdf
  - ocr
  - document
  - conversion
  - text-extraction
---

# Nutrient Document Processing

## Kiedy używać
Przy przetwarzaniu dokumentów programistycznie. Aktywuj gdy:
- Parsujesz pliki PDF (ekstrakcja tekstu, tabel, metadanych)
- Implementujesz OCR (rozpoznawanie tekstu z obrazów/skanów)
- Konwertujesz między formatami dokumentów (PDF ↔ DOCX ↔ HTML)
- Ekstraktujesz strukturyzowane dane z dokumentów
- Przetwarzasz dokumenty batch (wiele plików naraz)

## Instrukcje
1. **PDF parsing**: używaj dedykowanych bibliotek (pdf-parse, PyPDF2, pdfplumber) zamiast regex na raw content. Tabele: pdfplumber > PyPDF2
2. **OCR pipeline**: preprocessing (deskew, denoise, binarize) → OCR engine (Tesseract, Google Vision, AWS Textract) → postprocessing (spell check, format)
3. **Text extraction**: preferuj natywną ekstrakcję tekstu (embedded text) nad OCR. OCR tylko dla skanów i obrazów
4. **Metadata handling**: ekstraktuj i zachowuj metadata (autor, data, tytuł, keywords). PDF: `document.info`, DOCX: `core_properties`
5. **Batch processing**: przetwarzaj pliki równolegle (worker pool). Limit pamięci per dokument. Retry z exponential backoff przy błędach
6. **Format conversion**: PDF → tekst (pdfplumber), PDF → HTML (pdf2htmlEX), DOCX → PDF (LibreOffice headless), HTML → PDF (Puppeteer, wkhtmltopdf)
7. **Table extraction**: pdfplumber dla prostych tabel, Camelot/Tabula dla złożonych. Waliduj liczbę kolumn i wierszy po ekstrakcji
8. **Error handling**: dokumenty mogą być uszkodzone, zaszyfrowane, zabezpieczone hasłem. Zawsze obsługuj te przypadki gracefully
9. **Output format**: strukturyzowany JSON z sekcjami, akapitami, tabelami. Zachowuj hierarchię nagłówków
10. **Privacy**: dokumenty mogą zawierać PII (dane osobowe). Nie loguj treści dokumentów. Usuwaj pliki tymczasowe po przetworzeniu

## Przykłady

```python
# PDF text extraction z pdfplumber
import pdfplumber

def extract_text_from_pdf(file_path: str) -> dict:
    """Extract text and tables from PDF."""
    result = {"pages": [], "metadata": {}}

    with pdfplumber.open(file_path) as pdf:
        result["metadata"] = {
            "pages_count": len(pdf.pages),
            "info": pdf.metadata,
        }

        for i, page in enumerate(pdf.pages):
            page_data = {
                "number": i + 1,
                "text": page.extract_text() or "",
                "tables": page.extract_tables() or [],
            }
            result["pages"].append(page_data)

    return result
```

```python
# OCR z Tesseract + preprocessing
from PIL import Image
import pytesseract

def ocr_with_preprocessing(image_path: str, lang: str = "pol+eng") -> str:
    """OCR with basic preprocessing for better accuracy."""
    img = Image.open(image_path)

    # Convert to grayscale
    img = img.convert("L")

    # Binarize (threshold)
    img = img.point(lambda x: 0 if x < 128 else 255)

    text = pytesseract.image_to_string(img, lang=lang)
    return text.strip()
```

```python
# Batch processing z error handling
import asyncio
from pathlib import Path

async def process_documents(
    input_dir: Path,
    output_dir: Path,
    max_concurrent: int = 4,
) -> list[dict]:
    """Process multiple documents concurrently."""
    semaphore = asyncio.Semaphore(max_concurrent)
    results = []

    async def process_one(file_path: Path) -> dict:
        async with semaphore:
            try:
                data = extract_text_from_pdf(str(file_path))
                output_path = output_dir / f"{file_path.stem}.json"
                # Save structured output
                return {"file": file_path.name, "status": "ok", "pages": len(data["pages"])}
            except Exception as e:
                return {"file": file_path.name, "status": "error", "error": str(e)}

    pdf_files = list(input_dir.glob("*.pdf"))
    tasks = [process_one(f) for f in pdf_files]
    results = await asyncio.gather(*tasks)
    return results
```

## Anty-wzorce
- Regex na raw PDF content — PDF to binarny format, nie plain text. Używaj bibliotek
- OCR na dokumentach z embedded text — niepotrzebny overhead i gorsza jakość
- Brak preprocessing przed OCR — skany bez deskew/denoise dają 30-50% gorsze wyniki
- Ładowanie całego PDF do pamięci — duże pliki (100+ MB) mogą zabić proces. Przetwarzaj page-by-page
- Logowanie treści dokumentów — mogą zawierać dane osobowe (RODO/GDPR)
- Brak retry przy batch processing — jeden uszkodzony plik nie powinien zatrzymać całego pipeline
- Ignorowanie encoding — dokumenty mogą mieć różne kodowania (UTF-8, Latin-1, Windows-1250)
