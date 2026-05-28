---
trigger: manual
command: "#amazon-doc"
description: "Amazon document writing workflow — guides through PR/FAQ, 6-pager, or WBR narrative creation"
globs: []
---

# Amazon Document Writing Workflow

## Activation
User types `#amazon-doc` to start guided Amazon document creation.

## Step 1: Document Type Selection
Ask the user which document type they want to create:
1. **PR/FAQ** — new product/feature/initiative (Working Backwards)
2. **6-Pager** — decision memo for leadership review
3. **WBR Narrative** — weekly business review commentary
4. **OP1/OP2 Narrative** — annual/mid-year planning document
5. **Promo Document** — promotion case with LP alignment

## Step 2: Context Gathering
For each document type, gather:
- **PR/FAQ**: Who is the customer? What problem are you solving? What's the proposed solution?
- **6-Pager**: What decision do you need? What's the background? What are the alternatives?
- **WBR Narrative**: Which metrics? What period? Any misses to explain?
- **OP1/OP2**: Which organization? What's the vision? What are the strategic pillars?
- **Promo Doc**: Who? Current level → target level? Key achievements?

## Step 3: Leadership Level
Ask the user's leadership level (L4-L8+) to calibrate:
- Document complexity and depth
- Expected scope of impact
- Appropriate LP references
- Data and analysis expectations

## Step 4: Draft Generation
Generate the document following the appropriate skill:
- PR/FAQ → activate `prfaq-generator` skill
- 6-Pager → activate `amazon-6-pager` skill
- WBR → activate `wbr-narrative-writer` skill
- OP1/OP2 → activate `amazon-operating-cadence` skill
- Promo → activate `amazon-leadership-principles` + `lp-story-writer` skills

## Step 5: Quality Check
Review the draft against Amazon writing standards:
- [ ] Narrative prose (not bullet points)?
- [ ] Data-driven claims with sources?
- [ ] Customer-centric framing?
- [ ] Tenets with explicit trade-offs (if applicable)?
- [ ] LP alignment visible?
- [ ] Appropriate depth for leadership level?
- [ ] Clear ask/decision request?

## Step 6: Iteration
Offer to refine specific sections based on user feedback.
