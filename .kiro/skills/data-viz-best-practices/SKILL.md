---
name: "Data Viz Best Practices"
version: "1.0.0"
description: "Chart type selection, color accessibility, data-ink ratio, misleading chart prevention, data storytelling principles"
tags:
  - data-visualization
  - charts
  - accessibility
  - data-ink-ratio
  - storytelling
---

# Data Viz Best Practices

## Kiedy używać
Aktywuj ten skill gdy:
- Choosing the right chart type for a given dataset
- Designing accessible visualizations (colorblind-safe palettes)
- Applying Tufte's data-ink ratio principle
- Reviewing charts for misleading patterns (truncated axes, 3D effects)
- Building data storytelling narratives with visualizations
- Creating executive-ready dashboards and reports

## Instrukcje

### Chart Type Selection Guide
```
Comparison:
  Bar chart (vertical): compare categories (≤15 items)
  Bar chart (horizontal): long category labels, ranked lists
  Grouped bar: compare sub-categories side by side
  Lollipop chart: cleaner alternative to bar chart

Trend over time:
  Line chart: continuous data, multiple series
  Area chart: show volume/magnitude over time (stacked for composition)
  Sparkline: inline trend indicator (KPI cards)

Composition:
  Stacked bar: parts of whole across categories
  Treemap: hierarchical composition (budget breakdown)
  Waffle chart: percentage as grid (more intuitive than pie)
  AVOID pie charts: humans compare angles poorly

Distribution:
  Histogram: frequency distribution of continuous data
  Box plot: median, quartiles, outliers across groups
  Violin plot: distribution shape comparison
  Heatmap: 2D distribution (time × category)

Relationship:
  Scatter plot: correlation between two variables
  Bubble chart: scatter + third dimension (size)
  Connected scatter: trajectory over time
```

### Color Accessibility
```
Colorblind-safe palettes:
  Okabe-Ito: #E69F00, #56B4E9, #009E73, #F0E442, #0072B2, #D55E00, #CC79A7
  Viridis: sequential palette safe for all color vision types

Rules:
  - Never use red/green as only differentiator — add shapes or patterns
  - Use 4:5:1 contrast ratio minimum for text on colored backgrounds
  - Test with colorblind simulator (Coblis, Sim Daltonism)
  - Use sequential palette for ordered data, diverging for +/- from center
  - Maximum 7 distinct colors per chart — beyond that, use grouping
```

### Data-Ink Ratio (Tufte)
```
Principle: maximize the share of ink used to present data

Remove:
  ✗ 3D effects (distort perception)
  ✗ Gridlines (use light or remove)
  ✗ Borders around charts
  ✗ Redundant legends (label directly)
  ✗ Background colors/gradients
  ✗ Decorative elements

Keep:
  ✓ Data points and lines
  ✓ Axis labels (minimal)
  ✓ Title (descriptive, not generic)
  ✓ Annotations on key data points
  ✓ Source attribution
```

### Avoiding Misleading Charts
```
Common deceptions:
  Truncated Y-axis: bar chart not starting at 0 exaggerates differences
  Dual Y-axis: different scales create false correlations
  Cherry-picked time range: showing only favorable period
  3D charts: perspective distorts relative sizes
  Area chart without stacking: overlapping areas hide data

Rules:
  - Bar charts MUST start Y-axis at 0
  - Line charts MAY start at non-zero (show trend, not magnitude)
  - Always label axes with units
  - Show full context (YoY, benchmark, target line)
  - Annotate anomalies — don't let readers guess
```

## Przykłady

### Example: Executive dashboard design
```
Layout (top to bottom):
  Row 1: 4 KPI cards (revenue, orders, conversion, NPS)
  Row 2: Line chart (trend) + Bar chart (comparison)
  Row 3: Table (top 10 detail) + Heatmap (time patterns)

Each chart has:
  - Descriptive title: "Monthly Revenue by Region (YTD)"
  - Subtitle with context: "Target: $12M | YoY: +15%"
  - Annotation on key events: "Price increase effective Mar 1"
  - Source: "Data: Finance DB, updated daily at 6am UTC"
```

## Anty-wzorce

1. **Pie charts for comparison**: use bar charts — angles are harder to compare than lengths
2. **Rainbow color schemes**: use sequential or categorical palettes — rainbow has no natural order
3. **Chart junk**: 3D effects, shadows, gradients add no information — remove them
4. **No title or context**: every chart needs a descriptive title and axis labels
5. **Too many data series**: >5 lines on one chart is unreadable — split or use small multiples
6. **Dual Y-axis**: creates false correlations — use two separate charts instead
7. **Ignoring the audience**: executives need summary KPIs, analysts need drill-down detail
