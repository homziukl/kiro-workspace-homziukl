---
name: "Presentation Creator"
version: "1.0.0"
description: "Tworzenie prezentacji korporacyjnych: slide structure, visual hierarchy, data visualization in slides, storytelling arc, executive presentations"
tags:
  - presentations
  - slides
  - corporate
  - storytelling
  - executive
---

# Presentation Creator

## Kiedy używać
- Executive presentations i board meetings
- Project kickoff i status presentations
- Technical architecture presentations
- Sales presentations i product demos
- All-hands i team meetings
- Conference talks i tech talks
- Training materials i workshops

## Instrukcje

### Presentation Structure (Storytelling Arc)
1. **Hook** (1 slide): surprising fact, question, or bold statement
2. **Context** (1-2 slides): why this matters now, background
3. **Problem** (1-2 slides): what's broken, data showing the gap
4. **Solution** (3-5 slides): proposed approach, how it works
5. **Evidence** (2-3 slides): data, case studies, prototypes
6. **Ask** (1 slide): what you need from the audience
7. **Appendix**: backup slides for Q&A

### Slide Design Principles
- **One idea per slide** — if you need two points, use two slides
- **6×6 rule**: max 6 bullet points, max 6 words each (better: no bullets at all)
- **Visual hierarchy**: title (28-36pt) → subtitle (20-24pt) → body (16-18pt)
- **White space**: 40% of slide should be empty (breathing room)
- **Consistent**: same fonts, colors, layout across all slides
- **Readable from back row**: minimum 24pt for body text in large rooms

### Slide Types

#### Title Slide
```
[Company Logo]

[Presentation Title]
[Subtitle / One-line description]

[Author Name] | [Date]
```

#### Data Slide
```
[Insight as title — not "Q2 Revenue" but "Q2 Revenue Grew 23% YoY"]

[ONE chart that proves the title]

[Source: data source, date]
```

#### Comparison Slide
```
[Before → After] or [Option A vs Option B]

┌─────────────┐    ┌─────────────┐
│   Before     │    │   After      │
│   [Metric]   │ →  │   [Metric]   │
│   [Visual]   │    │   [Visual]   │
└─────────────┘    └─────────────┘
```

#### Key Takeaway Slide
```
[Big number or statement in center]

"23% reduction in cycle time"

[One sentence of context below]
```

### Amazon vs PowerPoint Approach
| Aspect | Amazon 6-pager | PowerPoint |
|--------|---------------|------------|
| Format | Written narrative | Visual slides |
| Reading | Silent reading in meeting | Presenter talks |
| Depth | Deep, nuanced | High-level, visual |
| Best for | Complex decisions | Updates, pitches |
| Preparation | More author effort | More design effort |
| Retention | Higher (reading) | Lower (listening) |

### Data Visualization in Slides
- **Bar chart**: comparing categories (max 7 bars)
- **Line chart**: trends over time (max 3 lines)
- **Pie chart**: composition (max 5 slices, use sparingly)
- **Big number**: single KPI highlight (center of slide)
- **Table**: max 5 rows × 5 columns (more = appendix)
- **Before/After**: two charts side by side showing improvement

### Color Palette for Corporate
- Primary: company brand color
- Accent: complementary color for highlights
- Positive: green (#27ae60)
- Negative: red (#e74c3c)
- Neutral: dark gray (#2c3e50) for text
- Background: white or very light gray (#f8f9fa)
- Never: neon colors, gradients, 3D effects

### Presentation Checklist
- [ ] Clear narrative arc (hook → problem → solution → ask)
- [ ] One idea per slide
- [ ] Data visualizations are labeled and sourced
- [ ] Consistent design (fonts, colors, layout)
- [ ] Speaker notes for each slide
- [ ] Backup/appendix slides for anticipated questions
- [ ] Tested on projector/screen (colors, readability)
- [ ] Timed rehearsal (1-2 min per slide average)
- [ ] Printed handout version if needed

### Audience Adaptation
| Audience | Slides | Depth | Focus |
|----------|--------|-------|-------|
| C-Suite | 5-8 | Strategic | $ impact, decisions |
| VP/Director | 10-15 | Tactical | Trends, options, risks |
| Team | 15-25 | Detailed | Technical, how-to |
| External/Sales | 8-12 | Value-focused | Benefits, ROI, demos |
| Conference | 20-30 | Educational | Insights, examples, takeaways |

## Przykłady
```markdown
# Slide 1: Hook
"We're leaving $2M on the table every quarter."

# Slide 2: Context
Our order fulfillment process hasn't changed in 3 years.
Meanwhile, order volume grew 150%.

# Slide 3: Problem
[Chart: Cycle time increasing 15% QoQ while volume grows]
Current cycle time: 48h → Customer expectation: 24h

# Slide 4: Solution
Automated picking + ML-based routing = 60% faster fulfillment
[Architecture diagram]

# Slide 5: Evidence
Pilot results (Region West, 4 weeks):
- Cycle time: 48h → 18h (-63%)
- Error rate: 3% → 0.8% (-73%)
- Cost per order: $4.50 → $3.20 (-29%)

# Slide 6: Ask
Approve $500K investment for company-wide rollout.
Expected ROI: $2M/quarter savings = 1 quarter payback.
```

## Anty-wzorce
- Reading slides aloud (slides support the talk, they ARE NOT the talk)
- Wall of text on slides (if you need paragraphs, write a document)
- Too many slides (>30 for a 30-min talk)
- No narrative arc (random collection of facts)
- Fancy animations and transitions (distracting, not professional)
- Charts without labels, units, or source
- Inconsistent design across slides
- No speaker notes (relying on memory)
- Skipping rehearsal (timing, flow, transitions)
- No backup slides for Q&A (unprepared for tough questions)
