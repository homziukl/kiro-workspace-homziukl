---
name: "App Store Optimization"
version: "1.0.0"
description: "ASO strategies, screenshots, description optimization, keywords, reviews management, A/B testing for app stores"
tags:
  - aso
  - app-store
  - google-play
  - keywords
  - mobile-marketing
  - app-screenshots
---

# App Store Optimization

## Kiedy używać
Aktywuj ten skill gdy:
- Optimizing app listing for App Store or Google Play visibility
- Writing app titles, subtitles, and descriptions for discoverability
- Designing screenshots and preview videos for conversion
- Researching and selecting keywords for ASO
- Managing ratings and reviews strategy
- Running A/B tests on store listing elements

## Instrukcje

### App Store vs Google Play Differences
```
                    App Store (iOS)         Google Play (Android)
Title:              30 chars                30 chars
Subtitle:           30 chars                80 chars (short description)
Description:        4000 chars              4000 chars
Keywords field:     100 chars (hidden)      No separate field (indexed from description)
Screenshots:        up to 10               up to 8
Preview video:      up to 30s              up to 30s (YouTube)
Indexing:           title + subtitle +      title + short desc + full description
                    keyword field
```

### Keyword Research
```
Process:
  1. Brainstorm seed keywords (what users search for)
  2. Analyze competitors' keywords (App Annie, Sensor Tower)
  3. Check search volume and difficulty
  4. Prioritize: high volume + low competition + high relevance
  5. Place keywords strategically (title > subtitle > keyword field > description)

Rules:
  - Don't repeat keywords across title/subtitle/keyword field (Apple indexes all)
  - Use singular OR plural, not both (Apple treats as same)
  - Separate keywords with commas in keyword field (no spaces after comma)
  - Google Play: repeat important keywords 3-5 times naturally in description
  - Localize keywords per market (don't just translate)
```

### Screenshot Optimization
```
Best practices:
  - First 2 screenshots are most important (visible without scrolling)
  - Show key features, not onboarding screens
  - Add text overlays: benefit-focused headlines (not feature names)
  - Use device frames for context
  - Consistent visual style across all screenshots
  - Portrait for phones, landscape for tablets/iPad

Layout formula:
  Screenshot 1: Hero shot — main value proposition
  Screenshot 2: Key feature #1
  Screenshot 3: Key feature #2
  Screenshot 4: Social proof (ratings, awards, press)
  Screenshot 5: Call to action or unique differentiator
```

### Description Writing
```
Structure:
  Line 1-3: Hook — what problem does the app solve? (visible before "Read More")
  Features: bullet points with emoji ✅ for scannability
  Social proof: "Trusted by 1M+ users" / "Featured by Apple"
  CTA: "Download now and start..."

Google Play specific:
  - Front-load keywords in first 1-2 sentences
  - Use natural keyword density (3-5 mentions of primary keyword)
  - HTML formatting allowed: <b>, <i>, <u>
```

### Review Management
```
Respond to ALL negative reviews (1-2 star):
  - Acknowledge the issue
  - Apologize and offer solution
  - Provide contact for follow-up
  - Users can update their review after resolution

Prompt for reviews:
  - After positive moment (completed task, achievement)
  - Use native in-app review API (SKStoreReviewController / ReviewManager)
  - Max 3 prompts per year (Apple guideline)
  - Never incentivize reviews (against store policies)
```

## Przykłady

### Example: Keyword field optimization (iOS)
```
App: Fitness Tracker
Title: "FitTrack — Workout Planner"
Subtitle: "Exercise Log & Gym Tracker"
Keywords: "fitness,health,training,calories,steps,running,weight,diet,muscle,cardio"
(100 chars, no spaces, no duplicates from title/subtitle)
```

## Anty-wzorce

1. **Keyword stuffing in title**: unnatural titles get rejected — keep it readable and branded
2. **Generic screenshots**: showing settings or login screens — show value and features
3. **Ignoring localization**: ASO in local language dramatically improves conversion in non-English markets
4. **No A/B testing**: Google Play has built-in experiments — test screenshots, descriptions, icons
5. **Responding defensively to reviews**: always be empathetic — public responses reflect your brand
6. **Updating keywords without tracking**: measure keyword rankings before and after changes
7. **Same listing for all markets**: localize screenshots, descriptions, and keywords per country
