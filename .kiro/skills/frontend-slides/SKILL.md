---
name: "Frontend Slides"
version: "1.0.0"
description: "Zero-dependency HTML presentation builder with PPTX conversion"
tags:
  - slides
  - presentation
  - html
  - css
  - pptx
---

# Frontend Slides

## Kiedy używać
Przy tworzeniu prezentacji w czystym HTML/CSS bez zewnętrznych zależności. Aktywuj gdy:
- Budujesz prezentację jako statyczny HTML (bez reveal.js, impress.js itp.)
- Potrzebujesz responsywnych slajdów dopasowanych do projektora
- Implementujesz przejścia między slajdami w CSS
- Dodajesz speaker notes (notatki prelegenta)
- Przygotowujesz eksport do PPTX

## Instrukcje
1. **Struktura HTML**: każdy slajd to `<section class="slide">`, nawigacja przez `scroll-snap` lub JS keyboard handler
2. **Viewport**: `width: 1920px; height: 1080px` (16:9) jako bazowy rozmiar, skaluj przez `transform: scale()` do okna przeglądarki
3. **Typografia**: min. 24px dla body text, 48-72px dla tytułów. Sans-serif (system-ui, Inter, Roboto)
4. **Kolory**: wysoki kontrast — ciemny tekst na jasnym tle LUB jasny tekst na ciemnym tle. Unikaj gradientów na tekście
5. **Przejścia CSS**: `transition: transform 0.5s ease-in-out` między slajdami. Unikaj animacji > 1s
6. **Speaker notes**: ukryty `<aside class="notes">` w każdym slajdzie, widoczny w osobnym oknie (window.open)
7. **Keyboard navigation**: ArrowRight/ArrowLeft/Space/Enter dla nawigacji, Escape dla overview
8. **Print**: `@media print` — jeden slajd na stronę, ukryj nawigację i notes
9. **PPTX export**: użyj `pptxgenjs` library lub generuj XML ręcznie (Open XML format)
10. **Responsywność**: `@media (max-aspect-ratio: 16/9)` dla dopasowania do różnych projektorów

## Przykłady

```html
<!DOCTYPE html>
<html lang="pl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=1920">
  <title>Prezentacja</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    html { font-size: 24px; font-family: system-ui, sans-serif; }

    .deck {
      width: 100vw; height: 100vh;
      overflow: hidden; position: relative;
    }

    .slide {
      width: 1920px; height: 1080px;
      padding: 80px 120px;
      position: absolute; top: 0; left: 0;
      transform: translateX(100%);
      transition: transform 0.6s cubic-bezier(0.4, 0, 0.2, 1);
      display: flex; flex-direction: column; justify-content: center;
    }

    .slide.active { transform: translateX(0); }
    .slide.prev { transform: translateX(-100%); }

    .slide h1 { font-size: 3rem; margin-bottom: 1.5rem; }
    .slide p { font-size: 1.5rem; line-height: 1.6; }
    .slide .notes { display: none; }

    @media print {
      .slide { page-break-after: always; position: static; transform: none; }
    }
  </style>
</head>
<body>
  <div class="deck">
    <section class="slide active">
      <h1>Tytuł prezentacji</h1>
      <p>Podtytuł lub opis</p>
      <aside class="notes">Notatki prelegenta dla tego slajdu</aside>
    </section>
    <section class="slide">
      <h1>Drugi slajd</h1>
      <ul>
        <li>Punkt pierwszy</li>
        <li>Punkt drugi</li>
      </ul>
    </section>
  </div>
  <script>
    const slides = document.querySelectorAll('.slide');
    let current = 0;
    const go = (n) => {
      slides[current].classList.replace('active', 'prev');
      current = Math.max(0, Math.min(n, slides.length - 1));
      slides[current].classList.add('active');
      slides[current].classList.remove('prev');
    };
    document.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowRight' || e.key === ' ') go(current + 1);
      if (e.key === 'ArrowLeft') go(current - 1);
    });
  </script>
</body>
</html>
```

## Anty-wzorce
- Zbyt mały tekst (< 20px) — nieczytelny na projektorze z daleka
- Zbyt dużo tekstu na slajdzie — max 6-8 linii, reszta w speaker notes
- Animacje dłuższe niż 1s — rozpraszają, spowalniają prezentację
- Zależność od zewnętrznych CDN — prezentacja nie zadziała offline
- Brak keyboard navigation — prezenter musi klikać myszką
- Niski kontrast kolorów — szary tekst na białym tle jest niewidoczny na projektorze
- Brak `@media print` — drukowanie generuje chaos zamiast slajdów
