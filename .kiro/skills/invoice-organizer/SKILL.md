---
name: "Invoice Organizer"
version: "1.0.0"
description: "Organizacja faktur: OCR extraction, categorization, tax preparation, consistent naming"
tags:
  - invoices
  - finance
  - organization
  - ocr
---

# Invoice Organizer

## Kiedy używać
- Organizacja faktur i paragonów (papierowych i elektronicznych)
- Ekstrakcja danych z PDF/zdjęć faktur (OCR)
- Kategoryzacja wydatków (business, personal, tax-deductible)
- Przygotowanie do rozliczenia podatkowego
- Standaryzacja nazewnictwa plików faktur

## Instrukcje
1. **Ekstrakcja danych z faktury:**
   - Numer faktury
   - Data wystawienia i termin płatności
   - Sprzedawca (nazwa, NIP/VAT ID, adres)
   - Nabywca (nazwa, NIP/VAT ID)
   - Pozycje: opis, ilość, cena netto, VAT, brutto
   - Suma: netto, VAT, brutto
   - Metoda płatności i numer konta
2. **Naming convention:**
   - Format: `YYYY-MM-DD_vendor-name_invoice-number_amount.pdf`
   - Przykład: `2024-01-15_aws_INV-2024-001_1234.56-USD.pdf`
   - Lowercase, kebab-case, bez znaków specjalnych
3. **Folder structure:**
   ```
   invoices/
   ├── 2024/
   │   ├── Q1/
   │   │   ├── income/        # Faktury sprzedażowe
   │   │   └── expenses/      # Faktury kosztowe
   │   │       ├── software/
   │   │       ├── hosting/
   │   │       ├── office/
   │   │       └── other/
   │   ├── Q2/
   │   ├── Q3/
   │   └── Q4/
   └── templates/              # Szablony faktur
   ```
4. **Kategoryzacja wydatków:**
   - Software & SaaS (licencje, subskrypcje)
   - Hosting & Infrastructure (AWS, GCP, serwery)
   - Office (biuro, meble, sprzęt)
   - Travel (podróże służbowe)
   - Education (kursy, konferencje, książki)
   - Marketing (reklamy, narzędzia)
   - Professional services (księgowość, prawnik)
5. **Tax preparation:**
   - Podsumowanie per kategoria per kwartał
   - Suma VAT naliczony vs należny
   - Lista brakujących faktur (gaps w numeracji)
   - Export do CSV/Excel dla księgowego

## Przykłady
```python
import re
from pathlib import Path
from datetime import datetime

def rename_invoice(file_path, vendor, invoice_number, amount, currency='PLN'):
    """Rename invoice file to standard format."""
    date = datetime.now().strftime('%Y-%m-%d')
    vendor_clean = re.sub(r'[^a-z0-9]', '-', vendor.lower()).strip('-')
    new_name = f"{date}_{vendor_clean}_{invoice_number}_{amount}-{currency}.pdf"
    new_path = Path(file_path).parent / new_name
    Path(file_path).rename(new_path)
    return new_path

def quarterly_summary(invoices_dir):
    """Generate quarterly expense summary."""
    summary = {}
    for invoice in Path(invoices_dir).rglob('*.pdf'):
        parts = invoice.stem.split('_')
        if len(parts) >= 4:
            date_str = parts[0]
            vendor = parts[1]
            amount = float(parts[3].split('-')[0])
            quarter = f"Q{(int(date_str[5:7]) - 1) // 3 + 1}"
            key = f"{date_str[:4]}/{quarter}"
            summary.setdefault(key, []).append({
                'vendor': vendor, 'amount': amount
            })
    return summary
```

## Anty-wzorce
- Trzymanie faktur w jednym folderze bez struktury — chaos po 100+ fakturach
- Brak backup — faktury to dokumenty prawne, potrzebujesz kopii
- Ręczne wpisywanie danych z faktur — użyj OCR, zweryfikuj ręcznie
- Mieszanie walut bez przeliczenia — zawsze zaznacz walutę oryginalną
- Brak weryfikacji NIP/VAT ID — sprawdź w VIES (EU) lub CEIDG/KRS (PL)
- Usuwanie faktur przed upływem okresu przechowywania (5 lat w PL)
