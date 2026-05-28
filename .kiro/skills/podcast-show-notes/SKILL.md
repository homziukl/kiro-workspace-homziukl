---
name: "Podcast Show Notes"
version: "1.0.0"
description: "Episode summaries, timestamps, key takeaways, guest bios, SEO descriptions for podcast episodes"
tags:
  - podcast
  - show-notes
  - audio
  - content
  - seo
  - timestamps
---

# Podcast Show Notes

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik tworzy show notes do odcinka podcastu
- Potrzebne jest podsumowanie odcinka z timestamps
- Tworzenie opisu SEO-friendly do platform podcastowych
- Pisanie bio gościa do materiałów promocyjnych
- Repurposing treści podcastu na blog, social media, newsletter

## Instrukcje

### Show Notes Structure
```markdown
# Episode [Number]: [Title]

## Guest
**[Name]** — [Title] at [Company]
[1-2 sentence bio focusing on why they're relevant to this topic]
Links: [LinkedIn] | [Twitter/X] | [Website]

## Episode Summary
[2-3 paragraphs summarizing the conversation. Written in third person.
Focus on the key insights, not a play-by-play of the conversation.]

## Timestamps
- 00:00 — Introduction and guest welcome
- 02:15 — [Topic 1]: [brief description]
- 08:30 — [Topic 2]: [brief description]
- 15:45 — [Topic 3]: [brief description]
- 22:00 — Lightning round / rapid-fire questions
- 25:30 — Key takeaways and closing

## Key Takeaways
1. **[Takeaway 1]**: [1-2 sentence explanation]
2. **[Takeaway 2]**: [1-2 sentence explanation]
3. **[Takeaway 3]**: [1-2 sentence explanation]

## Resources Mentioned
- [Book/Tool/Article Name](link) — [brief context]
- [Book/Tool/Article Name](link) — [brief context]

## Quotes
> "[Memorable quote from the episode]" — [Guest Name]

## Subscribe & Follow
[Links to Apple Podcasts, Spotify, YouTube, RSS]
```

### SEO Description (for podcast platforms)
- Max 250 characters for Apple Podcasts subtitle
- Max 4000 characters for Apple Podcasts description
- Include target keywords naturally in first 2 sentences
- Front-load the most important information
- Include guest name and credentials for search discoverability

### SEO Description Template
```
[Guest Name], [Title] at [Company], joins us to discuss [main topic].
We cover [subtopic 1], [subtopic 2], and [subtopic 3].
Key insight: [most compelling takeaway in one sentence].

Perfect for [target audience] who want to [desired outcome].
```

### Timestamp Best Practices
- Timestamp every topic change (not every sentence)
- Use consistent format: MM:SS for episodes <1h, HH:MM:SS for longer
- Start with "00:00 — Introduction" (helps YouTube chapters)
- Include the topic name, not just "Discussion continues"
- Aim for timestamps every 3-7 minutes

### Guest Bio Formats
**Short (social media)**: [Name] is [Title] at [Company], known for [achievement]. [Twitter handle]
**Medium (show notes)**: [Name] is [Title] at [Company] with [X years] experience in [domain]. They're known for [achievement/book/project]. Previously at [notable company].
**Long (press kit)**: Full paragraph with career highlights, publications, speaking engagements.

### Repurposing Content
From one podcast episode, create:
1. **Blog post**: Expand key takeaways into a written article (800-1200 words)
2. **Social clips**: 3-5 short quotes or insights for Twitter/LinkedIn
3. **Audiogram**: 30-60 second audio clip with waveform visual
4. **Newsletter**: Episode summary + personal commentary
5. **YouTube**: Full episode with timestamps as chapters

## Przykłady

### Example: Tech podcast show notes
```markdown
# Episode 47: Building Resilient Microservices with Sarah Chen

## Guest
**Sarah Chen** — Principal Engineer at [Company]
Author of "Distributed Systems in Practice". 15 years building
systems that handle millions of requests per second.
Links: [LinkedIn] | [@sarahchen_dev] | [blog.sarahchen.dev]

## Episode Summary
Sarah Chen shares hard-won lessons from building microservices
at scale. We discuss why most teams adopt microservices too early,
the circuit breaker patterns that saved her team during Black Friday,
and her controversial take on service mesh adoption.

## Timestamps
- 00:00 — Welcome and Sarah's background
- 03:20 — "You probably don't need microservices yet"
- 09:45 — Circuit breaker patterns that actually work
- 18:30 — Service mesh: when it helps vs when it hurts
- 24:15 — The observability stack Sarah recommends
- 30:00 — Lightning round and closing thoughts

## Key Takeaways
1. **Start monolith, extract later**: Don't begin with microservices
   unless you have 50+ engineers and clear domain boundaries.
2. **Circuit breakers save Black Fridays**: Implement them at every
   service boundary, not just external calls.
3. **Observability > monitoring**: You need traces, not just metrics.
```

## Anty-wzorce

1. **No timestamps**: listeners can't find specific topics — always include timestamps
2. **Transcript dump**: pasting raw transcript as show notes — summarize and structure
3. **Missing links**: mentioning resources without providing URLs
4. **Generic bio**: "John is an expert" — include specific credentials and achievements
5. **SEO afterthought**: writing show notes without keywords — optimize from the start
6. **No repurposing**: creating show notes and stopping — extract maximum value from each episode
