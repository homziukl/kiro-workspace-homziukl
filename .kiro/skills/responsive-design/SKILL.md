---
name: "Responsive Design"
version: "1.0.0"
description: "Mobile-first, breakpoints, fluid typography, container queries, progressive enhancement"
tags:
  - responsive
  - mobile-first
  - breakpoints
  - fluid-typography
  - container-queries
  - progressive-enhancement
---

# Responsive Design

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie layoutów responsywnych (mobile → desktop)
- Definiowanie breakpoints i media queries
- Implementacja fluid typography i spacing
- Praca z container queries (component-level responsiveness)
- Optymalizacja dla różnych urządzeń (phone, tablet, desktop, large screen)
- Progressive enhancement — core functionality bez JS
- Testowanie responsywności w różnych viewportach

## Instrukcje

### Mobile-First Approach

Start from smallest screen, add complexity with `min-width`:
```css
/* Base: mobile (320px+) */
.card { padding: 1rem; }

/* Tablet (768px+) */
@media (min-width: 768px) {
  .card { padding: 1.5rem; display: grid; grid-template-columns: 1fr 1fr; }
}

/* Desktop (1024px+) */
@media (min-width: 1024px) {
  .card { padding: 2rem; grid-template-columns: 1fr 1fr 1fr; }
}
```

Why mobile-first:
- Forces content prioritization (what matters most?)
- Smaller CSS payload for mobile devices
- Progressive enhancement — add features as screen grows
- Easier to scale up than to strip down

### Breakpoint Strategy

| Name | Width | Typical Device |
|------|-------|----------------|
| xs | 0-479px | Small phones |
| sm | 480-767px | Large phones |
| md | 768-1023px | Tablets |
| lg | 1024-1279px | Laptops |
| xl | 1280-1535px | Desktops |
| 2xl | 1536px+ | Large screens |

Rules:
- Don't target specific devices — target content breakpoints
- Add breakpoints where the design breaks, not at device widths
- Max 4-5 breakpoints for most projects
- Use `em` for breakpoints in media queries (respects user font size)

### Fluid Typography

Scale font size smoothly between viewport widths:
```css
/* clamp(min, preferred, max) */
h1 { font-size: clamp(1.75rem, 1.2rem + 2vw, 3rem); }
p  { font-size: clamp(1rem, 0.9rem + 0.5vw, 1.25rem); }

/* Fluid spacing */
.section { padding: clamp(1rem, 0.5rem + 3vw, 4rem); }
```

Formula: `clamp(minSize, calc(minSize + (maxSize - minSize) * ((100vw - minViewport) / (maxViewport - minViewport))), maxSize)`

Simplified with clamp: `clamp(1rem, 0.5rem + 2vw, 2rem)`

### Container Queries

Component-level responsiveness (not viewport-level):
```css
.card-container {
  container-type: inline-size;
  container-name: card;
}

@container card (min-width: 400px) {
  .card { display: flex; gap: 1rem; }
  .card__image { width: 40%; }
}

@container card (min-width: 700px) {
  .card { flex-direction: row; }
  .card__image { width: 30%; }
}
```

When to use container queries vs media queries:
- **Media queries**: page-level layout (grid columns, sidebar visibility)
- **Container queries**: component-level layout (card layout, widget arrangement)

### Responsive Images
```html
<!-- Art direction: different crops per viewport -->
<picture>
  <source media="(min-width: 1024px)" srcset="hero-wide.webp" />
  <source media="(min-width: 768px)" srcset="hero-medium.webp" />
  <img src="hero-mobile.webp" alt="Hero image" loading="lazy" />
</picture>

<!-- Resolution switching: same image, different sizes -->
<img
  srcset="photo-400.webp 400w, photo-800.webp 800w, photo-1200.webp 1200w"
  sizes="(min-width: 1024px) 33vw, (min-width: 768px) 50vw, 100vw"
  src="photo-800.webp"
  alt="Product photo"
  loading="lazy"
/>
```

### Progressive Enhancement
```html
<!-- Layer 1: HTML (works everywhere) -->
<form action="/search" method="GET">
  <input type="search" name="q" />
  <button type="submit">Search</button>
</form>

<!-- Layer 2: CSS (visual enhancement) -->
<style>
  .search-form { display: flex; gap: 0.5rem; }
</style>

<!-- Layer 3: JS (interactive enhancement) -->
<script>
  // Add autocomplete, instant results, etc.
</script>
```

### Responsive Layout Patterns

#### Sidebar layout (collapses on mobile)
```css
.layout {
  display: grid;
  grid-template-columns: 1fr;
}
@media (min-width: 768px) {
  .layout { grid-template-columns: 250px 1fr; }
}
```

#### Auto-fit grid (responsive without media queries)
```css
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 1rem;
}
```

## Przykłady

### Example: Responsive navigation
```css
/* Mobile: hamburger menu */
.nav-links { display: none; }
.nav-toggle { display: block; }

/* Desktop: horizontal links */
@media (min-width: 768px) {
  .nav-links { display: flex; gap: 1.5rem; }
  .nav-toggle { display: none; }
}
```

### Example: Fluid type scale
```css
:root {
  --step-0: clamp(1rem, 0.93rem + 0.36vw, 1.25rem);
  --step-1: clamp(1.2rem, 1.08rem + 0.58vw, 1.56rem);
  --step-2: clamp(1.44rem, 1.25rem + 0.93vw, 1.95rem);
  --step-3: clamp(1.73rem, 1.44rem + 1.43vw, 2.44rem);
}
```

## Anty-wzorce

1. **Desktop-first**: stripping features for mobile is harder than adding for desktop
2. **Fixed pixel breakpoints**: use content-based breakpoints, not device-specific
3. **Hiding content on mobile**: if it's not needed on mobile, question if it's needed at all
4. **Horizontal scroll**: content should never overflow viewport horizontally
5. **Tiny tap targets**: minimum 44×44px for touch targets (WCAG 2.5.5)
6. **Viewport units for font-size alone**: `font-size: 3vw` — unreadable on small/large screens, use clamp()
7. **Ignoring landscape orientation**: test both portrait and landscape on tablets
8. **No testing on real devices**: emulators miss touch, performance, and rendering differences
