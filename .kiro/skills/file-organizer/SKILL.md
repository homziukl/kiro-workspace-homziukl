---
name: "File Organizer"
version: "1.0.0"
description: "Inteligentna organizacja plików: context-aware sorting, duplicate detection, naming conventions, folder structure"
tags:
  - files
  - organization
  - productivity
  - automation
---

# File Organizer

## Kiedy używać
- Porządkowanie chaotycznych folderów (Downloads, Desktop)
- Wykrywanie i usuwanie duplikatów
- Standaryzacja nazewnictwa plików
- Tworzenie struktury folderów dla projektu
- Archiwizacja starych plików

## Instrukcje
1. **Analiza stanu:**
   - Skanuj folder: typy plików, rozmiary, daty modyfikacji
   - Zidentyfikuj duplikaty (hash-based, nie name-based)
   - Znajdź duże pliki (>100MB) — kandydaci do archiwizacji
   - Znajdź stare pliki (>1 rok bez modyfikacji)
2. **Naming conventions:**
   - Dokumenty: `YYYY-MM-DD_description_v1.ext`
   - Zdjęcia: `YYYY-MM-DD_event_NNN.ext`
   - Projekty: `project-name/` z kebab-case
   - Unikaj: spacji (użyj `-` lub `_`), znaków specjalnych, zbyt długich nazw
3. **Folder structure:**
   ```
   ~/Documents/
   ├── projects/          # Active projects
   ├── archive/           # Completed projects (by year)
   │   ├── 2024/
   │   └── 2023/
   ├── finance/           # Invoices, receipts, tax
   ├── personal/          # Personal documents
   └── templates/         # Reusable templates
   ```
4. **Duplicate detection:**
   - Hash comparison (MD5/SHA256) — pewne wykrycie identycznych plików
   - Fuzzy matching nazw — wykrycie "prawie duplikatów"
   - Image similarity — perceptual hash dla zdjęć
5. **Automation:**
   - Watch folder (np. Downloads) → auto-sort by type
   - Cron job: weekly cleanup report
   - Git-ignore patterns dla temp files

## Przykłady
```python
import hashlib
from pathlib import Path
from collections import defaultdict

def find_duplicates(directory):
    """Find duplicate files by content hash."""
    hash_map = defaultdict(list)

    for file_path in Path(directory).rglob('*'):
        if file_path.is_file():
            file_hash = hashlib.md5(file_path.read_bytes()).hexdigest()
            hash_map[file_hash].append(str(file_path))

    return {h: paths for h, paths in hash_map.items() if len(paths) > 1}

def organize_by_type(source_dir, target_dir):
    """Sort files into folders by extension."""
    type_map = {
        'images': ['.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg'],
        'documents': ['.pdf', '.doc', '.docx', '.txt', '.md'],
        'spreadsheets': ['.xlsx', '.xls', '.csv'],
        'code': ['.py', '.js', '.ts', '.go', '.java'],
        'archives': ['.zip', '.tar', '.gz', '.rar'],
        'video': ['.mp4', '.mkv', '.avi', '.mov'],
        'audio': ['.mp3', '.wav', '.flac', '.m4a'],
    }

    for file_path in Path(source_dir).iterdir():
        if file_path.is_file():
            ext = file_path.suffix.lower()
            folder = 'other'
            for category, extensions in type_map.items():
                if ext in extensions:
                    folder = category
                    break
            dest = Path(target_dir) / folder
            dest.mkdir(parents=True, exist_ok=True)
            file_path.rename(dest / file_path.name)
```

## Anty-wzorce
- Usuwanie duplikatów bez backup — zawsze najpierw przenieś do trash
- Organizacja bez planu — najpierw ustal konwencje, potem sortuj
- Zbyt głęboka hierarchia folderów — max 3-4 poziomy
- Rename bez zachowania oryginalnej nazwy w metadata
- Automatyczne sortowanie bez dry-run — zawsze preview przed execute
- Ignorowanie symlinks i hardlinks — mogą prowadzić do utraty danych
