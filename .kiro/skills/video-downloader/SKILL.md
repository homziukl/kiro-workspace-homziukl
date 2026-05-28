---
name: "Video Downloader"
version: "1.0.0"
description: "Pobieranie video: yt-dlp, format selection, quality options, subtitle extraction, batch download"
tags:
  - video
  - download
  - media
  - yt-dlp
---

# Video Downloader

## Kiedy używać
- Pobieranie video z YouTube i innych platform
- Ekstrakcja audio z video (podcast, muzyka)
- Pobieranie napisów/transkrypcji
- Batch download playlist lub channel
- Konwersja formatów video

## Instrukcje
1. **Narzędzie:** yt-dlp (fork youtube-dl, aktywnie rozwijany)
   - Install: `pip install yt-dlp` lub `brew install yt-dlp`
   - Wspiera 1000+ stron (YouTube, Vimeo, Twitter, TikTok, etc.)
2. **Quality selection:**
   - Best quality: `-f "bestvideo+bestaudio"`
   - Specific resolution: `-f "bestvideo[height<=1080]+bestaudio"`
   - Audio only: `-x --audio-format mp3`
   - Small file: `-f "bestvideo[height<=720]+bestaudio"`
3. **Subtitles:**
   - Auto-generated: `--write-auto-sub`
   - Manual subs: `--write-sub`
   - Specific language: `--sub-lang en,pl`
   - Format: `--sub-format srt` (lub vtt, ass)
4. **Batch download:**
   - Playlist: `yt-dlp "playlist_url"`
   - From file: `yt-dlp -a urls.txt`
   - Channel: `yt-dlp "channel_url"`
   - Limit: `--playlist-items 1-10`
5. **Output naming:**
   - Template: `-o "%(title)s [%(id)s].%(ext)s"`
   - With date: `-o "%(upload_date)s - %(title)s.%(ext)s"`
   - Organized: `-o "%(channel)s/%(title)s.%(ext)s"`
6. **Post-processing:**
   - Merge: `--merge-output-format mp4`
   - Thumbnail: `--write-thumbnail`
   - Metadata: `--write-info-json`

## Przykłady
```bash
# Best quality MP4
yt-dlp -f "bestvideo[ext=mp4]+bestaudio[ext=m4a]" \
  --merge-output-format mp4 \
  "https://youtube.com/watch?v=VIDEO_ID"

# Audio only (podcast)
yt-dlp -x --audio-format mp3 --audio-quality 0 \
  "https://youtube.com/watch?v=VIDEO_ID"

# With subtitles
yt-dlp --write-auto-sub --sub-lang en \
  --convert-subs srt \
  "https://youtube.com/watch?v=VIDEO_ID"

# Batch playlist (720p max, with metadata)
yt-dlp -f "bestvideo[height<=720]+bestaudio" \
  --merge-output-format mp4 \
  --write-info-json --write-thumbnail \
  -o "%(playlist_index)03d - %(title)s.%(ext)s" \
  "https://youtube.com/playlist?list=PLAYLIST_ID"

# List available formats (before downloading)
yt-dlp -F "https://youtube.com/watch?v=VIDEO_ID"
```

```python
import subprocess

def download_video(url, output_dir='downloads', quality='1080'):
    cmd = [
        'yt-dlp',
        '-f', f'bestvideo[height<={quality}]+bestaudio',
        '--merge-output-format', 'mp4',
        '-o', f'{output_dir}/%(title)s.%(ext)s',
        url
    ]
    subprocess.run(cmd, check=True)
```

## Anty-wzorce
- Pobieranie bez sprawdzenia praw autorskich — respektuj copyright
- Używanie youtube-dl zamiast yt-dlp — youtube-dl jest porzucony
- Pobieranie w max quality gdy nie potrzebujesz — marnowanie bandwidth i storage
- Brak `-F` przed download — sprawdź dostępne formaty najpierw
- Hardcoding URL w skryptach — używaj pliku z listą URL
- Ignorowanie rate limiting — dodaj `--sleep-interval 5` dla batch downloads
