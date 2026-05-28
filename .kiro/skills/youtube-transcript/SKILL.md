---
name: "YouTube Transcript"
version: "1.0.0"
description: "Transkrypcje YouTube: fetch transcript, summarize, extract key points, timestamps"
tags:
  - youtube
  - transcript
  - summary
  - content
---

# YouTube Transcript

## Kiedy używać
- Pobieranie transkrypcji z filmów YouTube
- Podsumowanie długich filmów (wykłady, konferencje, podcasty)
- Ekstrakcja key points z timestamps
- Tworzenie notatek z video content
- Przeszukiwanie treści video tekstowo

## Instrukcje
1. **Pobierz transkrypcję:**
   - Python: `youtube-transcript-api` (najszybsze, bez pobierania video)
   - yt-dlp: `--write-auto-sub --skip-download` (backup method)
   - Sprawdź dostępne języki przed pobraniem
2. **Przetwórz transkrypcję:**
   - Usuń duplikaty (auto-generated subs mają overlapping segments)
   - Połącz krótkie segmenty w zdania
   - Zachowaj timestamps dla key moments
   - Oczyść z filler words jeśli potrzeba
3. **Podsumowanie:**
   - TL;DR: 2-3 zdania — o czym jest film
   - Key points: 5-10 najważniejszych punktów z timestamps
   - Action items: co viewer powinien zrobić po obejrzeniu
   - Quotes: najciekawsze cytaty z timestamps
4. **Output format:**
   - Markdown z timestamps jako linkami `[MM:SS]`
   - Sekcje odpowiadające rozdziałom video (jeśli dostępne)
   - Table of contents na górze

## Przykłady
```python
from youtube_transcript_api import YouTubeTranscriptApi

def get_transcript(video_id, language='en'):
    """Fetch and format YouTube transcript."""
    transcript = YouTubeTranscriptApi.get_transcript(video_id, languages=[language])

    # Format with timestamps
    formatted = []
    for entry in transcript:
        minutes = int(entry['start'] // 60)
        seconds = int(entry['start'] % 60)
        timestamp = f"[{minutes:02d}:{seconds:02d}]"
        formatted.append(f"{timestamp} {entry['text']}")

    return '\n'.join(formatted)

def get_available_languages(video_id):
    """Check which transcript languages are available."""
    transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
    manual = [t.language_code for t in transcript_list._manually_created_transcripts.values()]
    auto = [t.language_code for t in transcript_list._generated_transcripts.values()]
    return {'manual': manual, 'auto': auto}

# Usage
video_id = 'dQw4w9WgXcQ'  # extract from URL
transcript = get_transcript(video_id)
print(transcript)
```

```markdown
## Video Summary: "How to Build a Startup" (45 min)

### TL;DR
Talk about lean startup methodology — validate before building,
talk to customers first, iterate fast.

### Key Points
- [02:15] Start with the problem, not the solution
- [08:30] Talk to 50 customers before writing code
- [15:45] MVP = minimum VIABLE product (must solve core problem)
- [23:10] Metrics that matter: retention > acquisition
- [31:00] Pivot ≠ failure — it's learning
- [38:20] Fundraising: traction > idea

### Action Items
1. Write down your top 3 assumptions
2. Design 5 customer interview questions
3. Build a landing page before building the product
```

## Anty-wzorce
- Poleganie wyłącznie na auto-generated subs — mają błędy, szczególnie z terminologią techniczną
- Podsumowanie bez timestamps — użytkownik nie może zweryfikować
- Ignorowanie kontekstu video (slajdy, demo) — transkrypcja to tylko audio
- Pobieranie transkrypcji bez sprawdzenia języka — auto-detect może być błędny
- Traktowanie transkrypcji jako 100% accurate — zawsze zaznacz że to auto-generated
