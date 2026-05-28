---
name: "Newsletter Creator"
version: "1.0.0"
description: "Tworzenie newsletterów: internal newsletters, team updates, product announcements, HTML email templates, engagement metrics"
tags:
  - newsletter
  - email
  - communication
  - corporate
  - internal-comms
---

# Newsletter Creator

## Kiedy używać
- Weekly/monthly internal team newsletters
- Product update announcements
- Engineering blog / tech digest
- Company-wide announcements
- Customer-facing product newsletters
- Onboarding email sequences
- Event recap communications

## Instrukcje

### Newsletter Structure
```markdown
# [Newsletter Name] — [Edition/Date]

## 🎯 TL;DR (Top 3)
1. [Most important news — one sentence]
2. [Second most important — one sentence]
3. [Third — one sentence]

## 📰 Main Story
[2-3 paragraphs about the biggest news/achievement]
[Include data, quotes, or visuals]

## 🚀 Product Updates
- **[Feature 1]**: [One-line description] → [Link]
- **[Feature 2]**: [One-line description] → [Link]

## 📊 Metrics Corner
| Metric | This Period | Last Period | Trend |
|--------|-----------|------------|-------|
| [KPI 1] | [Value] | [Value] | ↑/↓ |

## 👥 Team Spotlight
[Short profile or achievement recognition]

## 📅 Upcoming
- [Event 1] — [Date]
- [Event 2] — [Date]

## 💡 Quick Tip
[One actionable tip related to team's work]

---
[Unsubscribe] | [Feedback] | [Archive]
```

### Subject Line Best Practices
- Length: 30-50 characters (mobile-friendly)
- Personalization: include team name or recipient context
- Urgency without clickbait: specific, honest, compelling
- A/B test: try 2 variants, measure open rate

| Pattern | Example | When |
|---------|---------|------|
| Number | "5 things that shipped this week" | Digest/roundup |
| Question | "Did you know we hit 99.99% uptime?" | Engagement |
| News | "[Product] v2.0 is live" | Announcements |
| Personal | "Your team's Q2 highlights" | Personalized |
| Emoji | "🚀 Sprint 14 shipped — here's what's new" | Casual/internal |

### Writing Style for Newsletters
- **Scannable**: headers, bullets, bold key phrases
- **Concise**: 500-800 words total (3-5 min read)
- **Conversational**: write like you're talking to a colleague
- **Visual**: include at least 1 image/chart/screenshot
- **Actionable**: every section has a link or next step
- **Consistent**: same format every edition (readers know what to expect)

### HTML Email Template
```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>[Newsletter Name]</title>
</head>
<body style="margin:0; padding:0; background:#f4f4f4; font-family:Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0">
    <tr>
      <td align="center" style="padding:20px 0;">
        <table width="600" cellpadding="0" cellspacing="0"
               style="background:#ffffff; border-radius:8px;">
          <!-- Header -->
          <tr>
            <td style="padding:30px; background:#2c3e50; border-radius:8px 8px 0 0;">
              <h1 style="color:#ffffff; margin:0; font-size:24px;">
                [Newsletter Name]
              </h1>
              <p style="color:#bdc3c7; margin:5px 0 0; font-size:14px;">
                [Edition] — [Date]
              </p>
            </td>
          </tr>
          <!-- Content -->
          <tr>
            <td style="padding:30px;">
              <h2 style="color:#2c3e50; font-size:20px;">🎯 This Week</h2>
              <p style="color:#000000; font-size:16px; line-height:1.6;">
                [Content here]
              </p>
            </td>
          </tr>
          <!-- Footer -->
          <tr>
            <td style="padding:20px 30px; background:#ecf0f1; border-radius:0 0 8px 8px;">
              <p style="color:#000000; font-size:12px; margin:0;">
                [Team Name] | <a href="#">Unsubscribe</a> | <a href="#">Feedback</a>
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>
```

### Engagement Metrics
| Metric | Good | Great | Action if Low |
|--------|------|-------|---------------|
| Open Rate | >40% | >60% | Improve subject lines |
| Click Rate | >10% | >20% | Better CTAs, more relevant links |
| Read Time | >2 min | >3 min | More engaging content |
| Feedback | Any | Positive | Survey, ask what they want |
| Unsubscribe | <2% | <1% | Review frequency, relevance |

### Newsletter Calendar
| Week | Theme | Main Story | Deadline |
|------|-------|-----------|----------|
| W1 | Monthly recap | KPI review | Thursday |
| W2 | Product focus | Feature deep-dive | Thursday |
| W3 | Team spotlight | Interview/profile | Thursday |
| W4 | Industry/learning | Tech trend, book review | Thursday |

### Content Sourcing
- **Automated**: pull from Jira (shipped features), GitHub (merged PRs), dashboards (metrics)
- **Contributed**: ask team leads for 1-2 bullet points weekly
- **Curated**: interesting articles, conference talks, industry news
- **Recognition**: shout-outs, achievements, milestones
- **Upcoming**: events, deadlines, important dates

## Przykłady
See templates above.

## Anty-wzorce
- Too long (>1000 words — people won't read it)
- Too frequent (daily newsletter = noise, weekly/biweekly = sweet spot)
- No consistent schedule (readers don't know when to expect it)
- All text, no visuals (boring, low engagement)
- No TL;DR (busy people need the summary upfront)
- Generic content (not relevant to the audience)
- No feedback mechanism (can't improve without input)
- HTML that breaks in Outlook (test across email clients)
- No mobile optimization (>50% read on mobile)
- Sending without proofreading (typos kill credibility)
