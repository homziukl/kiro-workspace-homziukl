---
name: "SEO Content Optimizer"
version: "1.0.0"
description: "Keyword research, meta descriptions, heading structure, internal linking, readability scoring for search-optimized content"
tags:
  - seo
  - content
  - keywords
  - meta
  - optimization
  - search
---

# SEO Content Optimizer

## Kiedy używać
Aktywuj ten skill gdy:
- Użytkownik pisze artykuł/blog post i chce go zoptymalizować pod SEO
- Potrzebna jest analiza słów kluczowych i struktury nagłówków
- Tworzenie meta descriptions, title tags, Open Graph tags
- Optymalizacja istniejącej treści pod wyszukiwarki
- Planowanie strategii content marketingowej z perspektywy SEO
- Analiza struktury linkowania wewnętrznego

## Instrukcje

### Keyword Research Process
1. **Seed keywords**: Start with 3-5 main topics the content covers
2. **Long-tail expansion**: Expand each seed into question-based queries
   - "What is [topic]?" / "How to [topic]?" / "[topic] vs [alternative]"
   - "[topic] best practices" / "[topic] tutorial" / "[topic] examples"
3. **Intent classification**: Categorize each keyword by search intent
   - Informational: "what is", "how to", "guide", "tutorial"
   - Navigational: brand names, specific tools
   - Commercial: "best", "review", "comparison", "vs"
   - Transactional: "buy", "pricing", "download", "sign up"
4. **Primary keyword**: One main keyword per page (in title, H1, first paragraph)
5. **Secondary keywords**: 3-5 related keywords woven naturally into content

### Title Tag Optimization
- Length: 50-60 characters (Google truncates at ~60)
- Primary keyword near the beginning
- Include a benefit or hook: "Guide", "Tutorial", "in 2024", "[X] Ways"
- Format: `[Primary Keyword]: [Benefit] | [Brand]`
- Examples:
  - ✅ "React Hooks Tutorial: 5 Patterns Every Developer Needs"
  - ❌ "My Blog Post About Some React Stuff I Learned"

### Meta Description
- Length: 150-160 characters
- Include primary keyword naturally
- Write a compelling summary that encourages clicks
- Include a call-to-action: "Learn how...", "Discover...", "Find out..."
- Template: `[What the page covers]. [Key benefit]. [CTA].`

### Heading Structure (H1-H6)
```
H1: [Primary keyword — one per page, matches title intent]
  H2: [Section 1 — secondary keyword]
    H3: [Subsection — long-tail keyword]
    H3: [Subsection — long-tail keyword]
  H2: [Section 2 — secondary keyword]
    H3: [Subsection]
  H2: [FAQ Section — question keywords]
    H3: [Question 1?]
    H3: [Question 2?]
```
Rules:
- One H1 per page (the main title)
- H2s for major sections (table of contents level)
- H3s for subsections within H2s
- Never skip levels (H1 → H3 without H2)
- Include keywords naturally — don't keyword-stuff

### Content Optimization Checklist
- [ ] Primary keyword in: title, H1, first 100 words, URL slug, meta description
- [ ] Secondary keywords in: H2s, body text, image alt text
- [ ] Content length: 1500+ words for competitive keywords (quality > quantity)
- [ ] Readability: Flesch-Kincaid Grade 6-8 for general audience
- [ ] Paragraphs: max 3-4 sentences each
- [ ] Lists and tables: break up text walls
- [ ] Images: at least 1 per 300 words, with descriptive alt text
- [ ] Internal links: 3-5 links to related content on your site
- [ ] External links: 2-3 links to authoritative sources
- [ ] URL slug: short, keyword-rich, hyphenated (`/react-hooks-tutorial`)

### Internal Linking Strategy
- Link to related content using descriptive anchor text (not "click here")
- Create topic clusters: pillar page → cluster pages → interlinks
- Link from high-authority pages to new content (passes link equity)
- Update old content with links to new related articles
- Aim for 3-5 internal links per 1000 words

### Readability Scoring
- **Flesch Reading Ease**: 60-70 (standard), 70-80 (easy), 80+ (very easy)
- **Sentence length**: average 15-20 words, max 25
- **Paragraph length**: 2-4 sentences max
- **Transition words**: use in 30%+ of sentences ("however", "therefore", "for example")
- **Passive voice**: less than 10% of sentences
- **Subheadings**: every 200-300 words

### Schema Markup Recommendations
```json
{
  "@type": "Article",
  "headline": "[Title]",
  "description": "[Meta description]",
  "author": { "@type": "Person", "name": "[Author]" },
  "datePublished": "[ISO date]",
  "image": "[Featured image URL]"
}
```
For tutorials: use `HowTo` schema. For FAQs: use `FAQPage` schema.

## Przykłady

### Example: Optimizing a blog post
```
Before: "My Thoughts on React"
After:  "React Hooks Tutorial: 5 Essential Patterns for 2024 | DevBlog"

Meta: "Master React Hooks with 5 practical patterns including useState,
useEffect, and custom hooks. Code examples and best practices included."

URL: /blog/react-hooks-tutorial

H1: React Hooks Tutorial: 5 Essential Patterns Every Developer Needs
  H2: What Are React Hooks?
  H2: Pattern 1: State Management with useState
  H2: Pattern 2: Side Effects with useEffect
  H2: Pattern 3: Custom Hooks for Reusable Logic
  H2: Pattern 4: Context with useContext
  H2: Pattern 5: Performance with useMemo and useCallback
  H2: Frequently Asked Questions
    H3: When should I use hooks vs class components?
    H3: Can I use hooks in existing projects?
```

## Anty-wzorce

1. **Keyword stuffing**: repeating the keyword 50 times — Google penalizes this
2. **Thin content**: 300-word articles targeting competitive keywords — won't rank
3. **Missing meta description**: Google generates one, but it's usually worse than yours
4. **Duplicate titles**: every page needs a unique title tag
5. **Ignoring search intent**: writing a sales page when people search for information
6. **No internal links**: orphan pages that nothing links to — invisible to search engines
7. **Walls of text**: no headings, no lists, no images — readers bounce, rankings drop
