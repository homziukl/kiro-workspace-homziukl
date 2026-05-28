---
name: "Image Enhancer"
version: "1.0.0"
description: "Poprawa jakości obrazów: resolution, sharpness, clarity, format conversion, batch processing"
tags:
  - images
  - enhancement
  - media
  - processing
---

# Image Enhancer

## Kiedy używać
- Poprawa jakości zdjęć (sharpness, brightness, contrast)
- Zmiana rozdzielczości (upscale/downscale)
- Konwersja formatów (PNG→WebP, JPEG→PNG, HEIC→JPEG)
- Batch processing wielu obrazów
- Optymalizacja rozmiaru pliku dla web

## Instrukcje
1. **Analiza obrazu:**
   - Rozdzielczość (width x height, DPI)
   - Format i compression level
   - Color space (RGB, CMYK, grayscale)
   - Rozmiar pliku
   - Histogram (exposure analysis)
2. **Enhancement techniques:**
   - **Sharpness:** unsharp mask (amount, radius, threshold)
   - **Contrast:** histogram equalization lub CLAHE (adaptive)
   - **Brightness:** gamma correction (nie linear — wygląda nienaturalnie)
   - **Noise reduction:** bilateral filter (zachowuje krawędzie)
   - **White balance:** auto lub manual (temperature + tint)
   - **Crop:** rule of thirds, straighten horizon
3. **Format optimization:**
   - Web: WebP (30% mniejszy niż JPEG przy tej samej jakości)
   - Photos: JPEG quality 80-85 (sweet spot size/quality)
   - Graphics/logos: PNG (lossless) lub SVG (vector)
   - Thumbnails: max 200KB, progressive JPEG
   - Retina: generuj @1x i @2x wersje
4. **Batch processing:**
   - Consistent settings across all images
   - Naming convention: `original-name_enhanced.ext`
   - Preserve EXIF metadata (opcjonalnie strip for privacy)
   - Progress reporting per file

## Przykłady
```python
from PIL import Image, ImageEnhance, ImageFilter

def enhance_image(input_path, output_path):
    img = Image.open(input_path)

    # Auto-enhance
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(1.2)  # 20% more contrast

    enhancer = ImageEnhance.Sharpness(img)
    img = enhancer.enhance(1.5)  # 50% sharper

    enhancer = ImageEnhance.Brightness(img)
    img = enhancer.enhance(1.1)  # 10% brighter

    # Save optimized
    img.save(output_path, 'WEBP', quality=85)

# Batch processing
from pathlib import Path
for img_path in Path('input/').glob('*.jpg'):
    enhance_image(str(img_path), f'output/{img_path.stem}_enhanced.webp')
```

```bash
# ImageMagick batch processing
mogrify -resize 1920x1080 -quality 85 -format webp *.jpg

# FFmpeg for format conversion
ffmpeg -i input.png -quality 85 output.webp
```

## Anty-wzorce
- Over-sharpening — artefakty halo wokół krawędzi
- Upscale bez AI — zwykły resize robi blur (użyj Real-ESRGAN lub similar)
- Ignorowanie color profile — konwersja sRGB↔AdobeRGB zmienia kolory
- JPEG quality 100 — ogromny plik, minimalna różnica vs 85
- Stripping EXIF bez pytania — użytkownik może potrzebować metadanych
- Batch processing bez preview — sprawdź 2-3 pliki przed przetworzeniem wszystkich
