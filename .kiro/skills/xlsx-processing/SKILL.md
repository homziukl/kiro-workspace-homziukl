---
name: "XLSX Processing"
version: "1.0.0"
description: "Spreadsheet manipulation: formulas, charts, data transformations, pivot tables"
tags:
  - spreadsheets
  - excel
  - xlsx
  - data
---

# XLSX Processing

## Kiedy używać
- Generowanie raportów w Excel
- Analiza danych z arkuszy
- Automatyczne tworzenie wykresów
- Import/export danych CSV ↔ XLSX

## Instrukcje
1. Python: `openpyxl` (read/write), `pandas` (analysis)
2. Node.js: `exceljs`, `xlsx`
3. Formuły: wstawiaj jako string (`=SUM(A1:A10)`)
4. Wykresy: `openpyxl.chart` (bar, line, pie, scatter)
5. Formatowanie: conditional formatting, cell styles, borders
6. Duże pliki: `openpyxl` w trybie read-only/write-only dla oszczędności pamięci

## Przykłady
```python
import openpyxl
wb = openpyxl.Workbook()
ws = wb.active
ws['A1'] = 'Name'
ws['B1'] = 'Value'
ws.append(['Item 1', 100])
wb.save('report.xlsx')
```

## Anty-wzorce
- Ładowanie całego pliku do pamięci (użyj read-only mode)
- Hardcoded column indices zamiast named ranges
- Brak walidacji danych wejściowych
