---
name: "PPTX Processing"
version: "1.0.0"
description: "PowerPoint: read/generate slides, layouts, templates, speaker notes, animations, export to PDF"
tags:
  - presentations
  - powerpoint
  - pptx
  - slides
---

# PPTX Processing

## Kiedy używać
- Automatyczne generowanie prezentacji z danych
- Ekstrakcja tekstu i obrazów z istniejących PPTX
- Tworzenie slide decks z szablonów
- Batch processing wielu prezentacji
- Export prezentacji do PDF

## Instrukcje
1. Python: `python-pptx` — read/write/modify PPTX
2. Node.js: `pptxgenjs` — generowanie od zera
3. Layouts: Title Slide, Title and Content, Two Content, Blank
4. Elementy: text boxes, images, tables, charts, shapes
5. Speaker notes: `slide.notes_slide.notes_text_frame`
6. Templates: otwórz istniejący PPTX jako bazę, modyfikuj slajdy
7. Export PDF: LibreOffice CLI `libreoffice --headless --convert-to pdf`

### Slide Structure
- Master slide → Layout → Slide (hierarchia formatowania)
- Placeholders: title, body, footer, slide number
- Każdy element ma position (left, top) i size (width, height) w EMU units

## Przykłady
```python
from pptx import Presentation
from pptx.util import Inches, Pt

prs = Presentation()
slide = prs.slides.add_slide(prs.slide_layouts[0])  # Title Slide
slide.shapes.title.text = "Quarterly Report"
slide.placeholders[1].text = "Q4 2025 Results"

# Add content slide with table
slide2 = prs.slides.add_slide(prs.slide_layouts[5])  # Blank
table = slide2.shapes.add_table(3, 4, Inches(1), Inches(2), Inches(8), Inches(3)).table
table.cell(0, 0).text = "Metric"
table.cell(0, 1).text = "Value"

prs.save('report.pptx')
```

## Anty-wzorce
- Hardcoded positions (użyj layouts i placeholders)
- Brak szablonu — każda prezentacja od zera
- Ignorowanie speaker notes (ważne dla prezentujących)
- Zbyt dużo tekstu na slajdzie (max 6 bullet points)
