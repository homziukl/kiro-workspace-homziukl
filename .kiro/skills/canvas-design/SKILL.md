---
name: "Canvas Design"
version: "1.0.0"
description: "Tworzenie visual art: design principles, color theory, typography, layout, PNG/PDF export"
tags:
  - design
  - visual
  - art
  - canvas
---

# Canvas Design

## Kiedy używać
- Tworzenie grafik, diagramów, infografik programowo
- Generowanie visual assets (banery, social media graphics, thumbnails)
- Projektowanie layoutów z zachowaniem design principles
- Export do PNG/PDF/SVG

## Instrukcje
1. **Określ cel i format:**
   - Social media: 1080x1080 (Instagram), 1200x628 (Facebook/LinkedIn), 1500x500 (Twitter header)
   - Prezentacja: 1920x1080 (16:9)
   - Print: 300 DPI minimum, CMYK color space
   - Web: 72 DPI, RGB, max 200KB per image
2. **Color theory:**
   - Complementary: kolory naprzeciwko na kole barw (wysoki kontrast)
   - Analogous: kolory obok siebie (harmonia)
   - Triadic: 3 kolory równomiernie rozłożone (dynamika)
   - 60-30-10 rule: dominant (60%), secondary (30%), accent (10%)
   - Contrast ratio: min 4.5:1 dla tekstu (WCAG AA)
3. **Typography:**
   - Max 2 fonty: heading + body
   - Hierarchy: size, weight, color — nie wszystko naraz
   - Line height: 1.4-1.6 dla body text
   - Letter spacing: lekko zwiększ dla uppercase
4. **Layout principles:**
   - Grid system: 12-column lub 8-column
   - Whitespace: nie bój się pustej przestrzeni — to nie "zmarnowane miejsce"
   - Alignment: wszystko wyrównane do grid — chaos = nieprofesjonalnie
   - Visual hierarchy: eye flow od najważniejszego do najmniej ważnego
   - Rule of thirds: umieść kluczowe elementy na przecięciach
5. **Programmatic generation:**
   - Python: Pillow (PIL), cairo, reportlab (PDF)
   - JavaScript: Canvas API, fabric.js, p5.js
   - SVG: d3.js, snap.svg

## Przykłady
```python
from PIL import Image, ImageDraw, ImageFont

# Create social media graphic
img = Image.new('RGB', (1080, 1080), color='#1a1a2e')
draw = ImageDraw.Draw(img)

# Add text with hierarchy
title_font = ImageFont.truetype('fonts/Inter-Bold.ttf', 64)
body_font = ImageFont.truetype('fonts/Inter-Regular.ttf', 28)

draw.text((80, 400), "Design Principles", font=title_font, fill='#e94560')
draw.text((80, 500), "Color • Typography • Layout", font=body_font, fill='#ffffff')

img.save('output.png', quality=95)
```

```javascript
// Canvas API example
const canvas = document.createElement('canvas');
canvas.width = 1200;
canvas.height = 628;
const ctx = canvas.getContext('2d');

// Background gradient
const gradient = ctx.createLinearGradient(0, 0, 1200, 628);
gradient.addColorStop(0, '#667eea');
gradient.addColorStop(1, '#764ba2');
ctx.fillStyle = gradient;
ctx.fillRect(0, 0, 1200, 628);

// Title text
ctx.font = 'bold 48px Inter';
ctx.fillStyle = '#ffffff';
ctx.textAlign = 'center';
ctx.fillText('Your Title Here', 600, 314);
```

## Anty-wzorce
- Zbyt wiele kolorów — max 3-4 w jednej grafice
- Tekst na busy background bez overlay — nieczytelny
- Brak contrast ratio check — tekst musi być czytelny
- Ignorowanie safe zones (social media obcinają krawędzie)
- Używanie Comic Sans lub Papyrus — chyba że ironicznie
- Brak spójności wizualnej między grafikami w serii
