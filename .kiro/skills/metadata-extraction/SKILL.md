---
name: "Metadata Extraction"
version: "1.0.0"
description: "Ekstrakcja metadanych: EXIF, PDF metadata, file properties, forensic analysis"
tags:
  - metadata
  - forensics
  - files
  - exif
---

# Metadata Extraction

## Kiedy używać
- Ekstrakcja EXIF z zdjęć (lokalizacja, aparat, data, ustawienia)
- Analiza metadanych PDF (autor, daty, software, wersja)
- Forensic analysis plików (kto stworzył, kiedy, czym)
- Audyt prywatności — jakie dane osobowe są w plikach
- Batch metadata extraction i raportowanie

## Instrukcje
1. **EXIF (zdjęcia — JPEG, TIFF, RAW):**
   - Camera: make, model, lens
   - Settings: ISO, aperture, shutter speed, focal length
   - GPS: latitude, longitude, altitude (⚠️ privacy!)
   - Date: original, digitized, modified
   - Software: editing software used
   - Thumbnail: embedded preview image
2. **PDF metadata:**
   - Author, title, subject, keywords
   - Creator (software), producer (PDF library)
   - Creation date, modification date
   - PDF version, page count
   - Encryption status, permissions
   - Embedded fonts, images count
3. **Office documents (DOCX, XLSX, PPTX):**
   - Author, last modified by
   - Company, manager
   - Creation/modification dates
   - Revision count, editing time
   - Template used
4. **Audio/Video:**
   - Duration, bitrate, codec
   - Artist, album, title, genre (ID3 tags)
   - Resolution, frame rate (video)
   - Recording date, location
5. **Privacy audit:**
   - Zidentyfikuj PII (Personally Identifiable Information) w metadanych
   - GPS coordinates w zdjęciach — lokalizacja domu/biura
   - Author names w dokumentach — prawdziwe imiona
   - Software versions — informacja o systemie
   - Rekomenduj stripping metadanych przed publikacją

## Przykłady
```python
# EXIF extraction with Pillow
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS

def extract_exif(image_path):
    img = Image.open(image_path)
    exif_data = img._getexif()
    if not exif_data:
        return {}

    metadata = {}
    for tag_id, value in exif_data.items():
        tag_name = TAGS.get(tag_id, tag_id)
        metadata[tag_name] = value

    return metadata

def extract_gps(exif_data):
    """Extract GPS coordinates from EXIF."""
    gps_info = exif_data.get('GPSInfo', {})
    if not gps_info:
        return None

    def to_degrees(value):
        d, m, s = value
        return d + (m / 60.0) + (s / 3600.0)

    lat = to_degrees(gps_info.get(2, (0, 0, 0)))
    lon = to_degrees(gps_info.get(4, (0, 0, 0)))

    if gps_info.get(1) == 'S': lat = -lat
    if gps_info.get(3) == 'W': lon = -lon

    return {'latitude': lat, 'longitude': lon}
```

```python
# PDF metadata with PyPDF2
from PyPDF2 import PdfReader

def extract_pdf_metadata(pdf_path):
    reader = PdfReader(pdf_path)
    info = reader.metadata
    return {
        'author': info.author,
        'creator': info.creator,
        'producer': info.producer,
        'title': info.title,
        'subject': info.subject,
        'creation_date': info.creation_date,
        'modification_date': info.modification_date,
        'pages': len(reader.pages),
        'encrypted': reader.is_encrypted,
    }
```

```bash
# ExifTool (most comprehensive, supports 400+ file types)
exiftool image.jpg                    # All metadata
exiftool -gps:all image.jpg           # GPS only
exiftool -all= image.jpg              # Strip ALL metadata
exiftool -overwrite_original -all= *.jpg  # Batch strip
```

## Anty-wzorce
- Publikowanie zdjęć z GPS metadata — ujawnia lokalizację
- Wysyłanie dokumentów z author/company metadata — ujawnia tożsamość
- Brak stripping metadanych przed udostępnieniem publicznie
- Poleganie na dacie modyfikacji pliku — łatwo zmienić, EXIF jest pewniejszy
- Ignorowanie embedded thumbnails — mogą zawierać oryginalny obraz (przed crop/edit)
- Usuwanie metadanych z archiwów — zachowaj oryginały z metadanymi, strip kopie
