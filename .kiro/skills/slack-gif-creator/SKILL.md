---
name: "Slack GIF Creator"
version: "1.0.0"
description: "Tworzenie GIF: size constraints, animation primitives, composable animations, Slack optimization"
tags:
  - gif
  - slack
  - animation
  - media
---

# Slack GIF Creator

## Kiedy używać
- Tworzenie animowanych GIF-ów do Slack/Teams/Discord
- Animowane demo produktu (screen recording → GIF)
- Reakcje i emoji animowane
- Tworzenie GIF z sekwencji obrazów
- Optymalizacja rozmiaru GIF dla platform komunikacyjnych

## Instrukcje
1. **Slack constraints:**
   - Max file size: 128MB (ale <5MB dla smooth preview)
   - Recommended: <2MB dla inline preview
   - Max dimensions: 500x500px dla emoji, dowolne dla wiadomości
   - Frame rate: 10-15 FPS (wystarczające, mniejszy plik)
   - Duration: 2-5 sekund (loop) — krótkie = lepsze
2. **Tworzenie GIF:**
   - **Z screen recording:** nagraj → crop → convert → optimize
   - **Z sekwencji obrazów:** frames → GIF
   - **Programowo:** Pillow (Python), ImageMagick, FFmpeg
   - **Z video:** FFmpeg extract → GIF
3. **Animation primitives:**
   - Fade in/out — opacity transition
   - Slide — position transition (left→right, top→bottom)
   - Scale — zoom in/out
   - Bounce — elastic easing
   - Pulse — scale up/down loop
   - Typewriter — text appearing letter by letter
4. **Optimization:**
   - Reduce colors: 256 → 64-128 (significant size reduction)
   - Reduce resolution: 50% smaller = 75% smaller file
   - Reduce frame rate: 24fps → 12fps
   - Crop to essential area — remove unnecessary pixels
   - Use gifsicle for lossless optimization
   - Consider APNG or WebP for better quality/size ratio
5. **Composable animations:**
   - Layer multiple primitives (fade + slide)
   - Stagger timing (element 1 at 0s, element 2 at 0.2s)
   - Easing functions: ease-in, ease-out, ease-in-out, bounce

## Przykłady
```python
from PIL import Image, ImageDraw, ImageFont

def create_text_gif(text, output_path, width=400, height=100, fps=12):
    """Create typewriter-effect GIF."""
    frames = []
    font = ImageFont.truetype('fonts/Inter-Bold.ttf', 32)

    for i in range(len(text) + 1):
        frame = Image.new('RGBA', (width, height), (45, 45, 45, 255))
        draw = ImageDraw.Draw(frame)
        draw.text((20, 30), text[:i], font=font, fill='white')
        # Add blinking cursor
        if i < len(text):
            cursor_x = 20 + draw.textlength(text[:i], font=font)
            draw.rectangle([cursor_x, 30, cursor_x + 2, 65], fill='white')
        frames.append(frame)

    # Hold last frame longer
    frames.extend([frames[-1]] * 10)

    frames[0].save(
        output_path,
        save_all=True,
        append_images=frames[1:],
        duration=1000 // fps,
        loop=0  # infinite loop
    )

create_text_gif("Hello Slack! 👋", "hello.gif")
```

```bash
# FFmpeg: video to optimized GIF
ffmpeg -i input.mp4 -vf "fps=12,scale=480:-1:flags=lanczos,\
  split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse" \
  -loop 0 output.gif

# Screen recording to GIF (macOS)
ffmpeg -i screen-recording.mov \
  -vf "fps=12,scale=600:-1" \
  -pix_fmt rgb8 output.gif

# Optimize with gifsicle
gifsicle -O3 --colors 128 --lossy=30 input.gif -o optimized.gif

# ImageMagick: images to GIF
convert -delay 8 -loop 0 frame_*.png animation.gif
```

```python
# Batch optimize GIFs for Slack
import subprocess
from pathlib import Path

def optimize_for_slack(input_path, output_path, max_size_kb=2048):
    """Optimize GIF to be under max_size_kb for Slack."""
    colors = 256
    lossy = 0

    while colors >= 32:
        subprocess.run([
            'gifsicle', '-O3',
            f'--colors={colors}',
            f'--lossy={lossy}',
            str(input_path), '-o', str(output_path)
        ], check=True)

        size_kb = Path(output_path).stat().st_size / 1024
        if size_kb <= max_size_kb:
            print(f"Optimized: {size_kb:.0f}KB ({colors} colors, lossy={lossy})")
            return True

        colors //= 2
        lossy += 20

    print(f"Could not optimize below {max_size_kb}KB")
    return False
```

## Anty-wzorce
- GIF >5MB — Slack nie pokaże inline preview, trzeba kliknąć
- Zbyt szybka animacja — 30fps w GIF to ogromny plik i boli oczy
- Zbyt wiele kolorów — GIF max 256, ale 64-128 wystarczy
- Brak loop — jednorazowa animacja w Slack jest bezużyteczna
- Full-screen recording bez crop — ogromny plik, mały tekst
- Ignorowanie dark mode — testuj GIF na jasnym i ciemnym tle
