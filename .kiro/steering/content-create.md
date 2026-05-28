---
trigger: manual
command: "#content-create"
description: "Content creation workflow — activate skills per content type (blog, video, podcast, social, email, copy)"
globs: []
---

# Content Creation Workflow

## Activation
User types `#content-create` to start guided content creation.

## Step 1: Content Type Selection
Ask the user what type of content they want to create:
1. **Blog post / Article** → activate `technical-blog-writer` + `seo-content-optimizer`
2. **Video script** → activate `video-script-writer`
3. **Podcast show notes** → activate `podcast-show-notes`
4. **Social media** → activate `social-media-manager`
5. **Email sequence** → activate `copywriting`
6. **Landing page / Ad copy** → activate `copywriting` + `seo-content-optimizer`
7. **Translation** → activate `translation-localization`

## Step 2: Context Gathering
For each content type, ask:
- **Blog**: Topic, target audience, keywords, desired length, technical depth
- **Video**: Platform (YouTube/TikTok/corporate), topic, target length, style
- **Podcast**: Episode topic, guest info, key discussion points
- **Social**: Platform(s), content pillar, campaign or standalone
- **Email**: Sequence type (welcome, nurture, launch), audience segment
- **Landing page**: Product/service, target audience, primary CTA
- **Translation**: Source language, target language(s), content type, tone

## Step 3: Create Content
Generate the content following the activated skill's patterns:
- Apply platform-specific best practices
- Include SEO optimization where relevant
- Create A/B variants for marketing content
- Add metadata (tags, descriptions, timestamps)

## Step 4: Review Checklist
- [ ] Content matches the target audience and platform
- [ ] SEO elements included (title, meta, headings, keywords)
- [ ] CTA is clear and specific
- [ ] Formatting is platform-appropriate
- [ ] Links and references are included
- [ ] Ready for publishing or needs design/production

## Step 5: Repurposing
Suggest how to repurpose the content for other platforms:
- Blog → social media snippets, newsletter, video script
- Video → blog post, social clips, podcast episode
- Podcast → blog post, social quotes, newsletter
