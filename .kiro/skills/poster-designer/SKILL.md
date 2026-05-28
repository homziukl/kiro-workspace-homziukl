---
name: "Poster Designer"
version: "1.0.0"
description: "Projektowanie plakatów i materiałów wizualnych: layout principles, typography hierarchy, color psychology, call-to-action, print vs digital"
tags:
  - poster
  - design
  - visual
  - corporate
  - branding
---

# Poster Designer

## Kiedy używać
- Corporate event posters i banners
- Internal communication posters (safety, values, announcements)
- Conference and meetup promotional materials
- Infographics i data visualization posters
- Product launch materials
- Training room posters i quick reference guides
- Digital signage content

## Instrukcje

### Layout Principles
- **Visual hierarchy**: eye follows: headline → image → body → CTA
- **Rule of thirds**: divide poster into 3×3 grid, place key elements at intersections
- **Z-pattern**: for text-heavy posters (top-left → top-right → bottom-left → bottom-right)
- **F-pattern**: for digital/web posters (scan left-to-right, then down)
- **White space**: minimum 30% empty space (breathing room, not wasted space)
- **Alignment**: everything aligned to grid — no floating elements
- **Proximity**: related items grouped together, unrelated items separated

### Typography Hierarchy
| Level | Use | Size | Weight | Example |
|-------|-----|------|--------|---------|
| H1 | Main headline | 48-72pt | Bold/Black | Event name |
| H2 | Subtitle | 24-36pt | Semi-bold | Date and location |
| H3 | Section header | 18-24pt | Medium | Speaker names |
| Body | Details | 12-16pt | Regular | Description |
| Caption | Fine print | 8-10pt | Light | Legal, credits |

Rules:
- Max 2-3 font families per poster
- Sans-serif for headlines (impact, clarity)
- Serif or sans-serif for body (readability)
- Minimum 14pt for print body text, 16pt for digital
- Line height: 1.4-1.6× font size

### Color Psychology
| Color | Association | Corporate Use |
|-------|-----------|---------------|
| Blue | Trust, stability, professionalism | Finance, tech, healthcare |
| Green | Growth, sustainability, success | Environment, health, money |
| Red | Urgency, energy, passion | Sales, alerts, food |
| Orange | Creativity, enthusiasm, warmth | Innovation, youth, CTA buttons |
| Purple | Premium, wisdom, creativity | Luxury, education |
| Black | Elegance, authority, sophistication | Premium brands, formal |
| White | Clean, simple, modern | Tech, healthcare, minimalist |

Rules:
- Max 3-4 colors per poster (brand primary + accent + neutral + CTA)
- 60-30-10 rule: 60% dominant, 30% secondary, 10% accent
- Ensure contrast ratio ≥4.5:1 for text readability (WCAG AA)
- Test for colorblind accessibility (use patterns/shapes, not just color)

### Poster Formats

#### Event Poster (A3/A2)
```
┌──────────────────────────┐
│     [COMPANY LOGO]       │
│                          │
│   ████████████████████   │  ← Headline (48-72pt)
│   ████████████████████   │
│                          │
│   [Hero Image/Graphic]   │  ← Visual focal point
│                          │
│   Date: March 15, 2026   │  ← Key details (24pt)
│   Time: 14:00-17:00      │
│   Location: Room 301     │
│                          │
│   [Brief description     │  ← Body text (14-16pt)
│    2-3 lines max]        │
│                          │
│   ┌──────────────────┐   │
│   │  REGISTER NOW    │   │  ← CTA button
│   └──────────────────┘   │
│                          │
│   [QR Code] [Contact]    │  ← Action items
└──────────────────────────┘
```

#### Infographic Poster
```
┌──────────────────────────┐
│   [Title: Key Insight]   │
│                          │
│   ┌────┐ ┌────┐ ┌────┐  │  ← 3-5 key stats
│   │ 23%│ │ 4.2│ │ 99%│  │    (big numbers)
│   │    │ │    │ │    │  │
│   └────┘ └────┘ └────┘  │
│                          │
│   [Flow/Process Visual]  │  ← Main visualization
│   Step 1 → Step 2 → 3   │
│                          │
│   [Key Takeaway]         │  ← Bottom line
│   [Source: data source]  │
└──────────────────────────┘
```

### Print vs Digital Specifications
| Spec | Print | Digital |
|------|-------|---------|
| Resolution | 300 DPI | 72-150 DPI |
| Color mode | CMYK | RGB |
| Bleed | 3-5mm | None |
| Safe zone | 10mm from edge | 20px padding |
| File format | PDF (press-ready) | PNG/SVG/WebP |
| Max file size | N/A | <5MB (web), <50MB (signage) |

### Common Poster Sizes
| Name | Size (mm) | Size (inches) | Use |
|------|-----------|---------------|-----|
| A4 | 210×297 | 8.3×11.7 | Handouts, desk |
| A3 | 297×420 | 11.7×16.5 | Notice boards |
| A2 | 420×594 | 16.5×23.4 | Wall posters |
| A1 | 594×841 | 23.4×33.1 | Large displays |
| Digital 16:9 | 1920×1080px | — | Screens, signage |
| Social square | 1080×1080px | — | Instagram, Slack |

### Corporate Branding Compliance
- Always use approved logo (correct version, clear space)
- Follow brand color palette (primary, secondary, accent)
- Use approved fonts only
- Include required legal text (copyright, trademark)
- Follow brand guidelines for imagery style
- Get approval from brand team for external-facing materials

### HTML/CSS Poster Generation
```html
<div style="
  width: 420mm; height: 594mm;
  padding: 20mm;
  font-family: 'Inter', sans-serif;
  background: #ffffff;
  color: #2c3e50;
">
  <header style="text-align: center; margin-bottom: 30mm;">
    <img src="logo.svg" alt="Company" style="height: 15mm;">
    <h1 style="font-size: 48pt; font-weight: 800; margin: 10mm 0;">
      Event Title
    </h1>
    <p style="font-size: 24pt; color: #7f8c8d;">
      March 15, 2026 | 14:00-17:00
    </p>
  </header>
  <!-- Content sections -->
</div>
```

## Przykłady
See layout templates above.

## Anty-wzorce
- Too much text (poster ≠ document — max 50-75 words)
- No visual hierarchy (everything same size/weight)
- Low contrast text (light gray on white — unreadable)
- Missing CTA (what should the viewer DO?)
- Clip art and stock photos that look generic
- Too many fonts (max 3 families)
- Ignoring brand guidelines (off-brand colors, wrong logo)
- No QR code or URL for digital follow-up
- Print-ready file at 72 DPI (will look pixelated)
- Centered everything (use alignment grid for professional look)
