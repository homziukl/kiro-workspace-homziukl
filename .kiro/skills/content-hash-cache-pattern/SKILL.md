---
name: "Content Hash Cache Pattern"
version: "1.0.0"
description: "SHA-256 caching, cache invalidation, deduplication, incremental processing"
tags:
  - caching
  - hashing
  - deduplication
  - incremental-processing
  - optimization
---

# Content Hash Cache Pattern

## Kiedy używać
Przy optymalizacji przetwarzania plików lub danych. Aktywuj ten skill gdy:
- Przetwarzasz pliki i chcesz uniknąć ponownego przetwarzania niezmienionych
- Implementujesz cache invalidation opartą na zawartości (nie na czasie)
- Budujesz pipeline z deduplikacją danych
- Potrzebujesz incremental processing (przetwarzaj tylko zmienione)

## Instrukcje
1. **Content hash**: oblicz SHA-256 hash zawartości pliku/danych — hash zmienia się tylko gdy zawartość się zmieni
2. **Cache key**: użyj content hash jako klucza cache — automatyczna invalidation przy zmianie
3. **Deduplication**: identyczne pliki mają identyczny hash — przetwarzaj raz, referencuj wielokrotnie
4. **Incremental processing**: porównaj hash z poprzednim — przetwarzaj tylko gdy hash się zmienił
5. **Storage**: przechowuj hash → result mapping w pliku JSON, SQLite lub Redis
6. **Collision resistance**: SHA-256 ma 2^256 możliwych wartości — kolizje praktycznie niemożliwe
7. **Performance**: hash jest szybki do obliczenia, znacznie szybszy niż ponowne przetwarzanie
8. **Versioning**: dodaj wersję algorytmu do klucza cache (zmiana algorytmu = invalidation)

## Przykłady

```typescript
import { createHash } from 'crypto';
import { readFileSync, existsSync, writeFileSync } from 'fs';

interface CacheEntry {
  hash: string;
  result: unknown;
  processedAt: string;
}

class ContentHashCache {
  private cache: Map<string, CacheEntry>;
  private cachePath: string;

  constructor(cachePath: string) {
    this.cachePath = cachePath;
    this.cache = this.loadCache();
  }

  private computeHash(content: string): string {
    return createHash('sha256').update(content).digest('hex');
  }

  async processFile(filePath: string, processor: (content: string) => unknown): Promise<unknown> {
    const content = readFileSync(filePath, 'utf-8');
    const hash = this.computeHash(content);

    const cached = this.cache.get(filePath);
    if (cached && cached.hash === hash) {
      return cached.result; // Cache hit — skip processing
    }

    const result = processor(content); // Cache miss — process
    this.cache.set(filePath, { hash, result, processedAt: new Date().toISOString() });
    this.saveCache();
    return result;
  }
}
```

```python
# Python: incremental file processing
import hashlib
import json
from pathlib import Path

def content_hash(content: str) -> str:
    return hashlib.sha256(content.encode()).hexdigest()

def process_incrementally(files: list[Path], cache_path: Path) -> dict:
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    results = {}

    for file in files:
        content = file.read_text()
        file_hash = content_hash(content)

        if str(file) in cache and cache[str(file)]["hash"] == file_hash:
            results[str(file)] = cache[str(file)]["result"]  # cached
        else:
            result = expensive_processing(content)  # process
            cache[str(file)] = {"hash": file_hash, "result": result}
            results[str(file)] = result

    cache_path.write_text(json.dumps(cache, indent=2))
    return results
```

## Anty-wzorce
- Time-based cache invalidation dla plików (plik może się zmienić w dowolnym momencie)
- MD5 zamiast SHA-256 (MD5 ma znane kolizje, nie jest bezpieczny)
- Hashowanie ścieżki pliku zamiast zawartości (rename = false invalidation)
- Brak wersjonowania cache (zmiana algorytmu przetwarzania = stale cache)
- Cache w pamięci bez persystencji (utrata cache przy restarcie)
- Przetwarzanie wszystkich plików za każdym razem (brak incremental processing)
