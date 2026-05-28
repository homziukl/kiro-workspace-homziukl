---
trigger: manual
command: "#lp-check"
description: "LP alignment analysis — scores a document against Amazon Leadership Principles"
globs: []
---

# LP Alignment Analysis

## Activation
User types `#lp-check [document or paste text]` to analyze LP alignment.

## Step 1: Document Intake
Accept the document to analyze. Can be:
- Pasted text in chat
- Reference to a file in the workspace
- Promo doc, self-assessment, narrative, 6-pager, or any management document

## Step 2: LP Scan
Read the document and identify which Leadership Principles are demonstrated:
- Look for behavioral evidence (actions taken, decisions made)
- Look for quantified results
- Look for scope/impact indicators
- Note which LPs are explicitly mentioned vs implicitly demonstrated

## Step 3: Scoring
Score each relevant LP on a 1-5 scale:
- **5**: Role model — exceptional example with quantified impact at or above level
- **4**: Strong — clear behavioral evidence with measurable results
- **3**: Meets expectations — adequate demonstration for the level
- **2**: Developing — evidence present but weak or below level expectations
- **1**: Not demonstrated — LP mentioned but no behavioral evidence

## Step 4: Level Calibration
Assess if the demonstrated behaviors match the target level:
- L4: Team-level execution and direct impact
- L5: Cross-team process ownership and broader impact
- L6: Org-level mechanism creation and strategic thinking
- L7: Multi-org strategic direction and talent development
- L8+: Enterprise/industry-level impact and vision

## Step 5: Output Report
Generate a structured report:

```
## LP Alignment Report — [Document Title]

### Scoring Summary
| LP                        | Score | Evidence Quality | Level Match |
|---------------------------|-------|-----------------|-------------|
| Customer Obsession        | X/5   | Strong/Moderate/Weak | ✅/⚠️/🔴 |
| Ownership                 | X/5   | ...             | ...         |
| [continue for relevant LPs] |     |                 |             |

### Strengths (Top 3 LPs)
1. [LP Name]: [specific evidence from document]

### Gaps (Missing or Weak LPs)
1. [LP Name]: [what's missing, suggestion to strengthen]

### Recommendations
- [Specific suggestions to improve LP alignment]
- [Missing data points or examples to add]
- [Level calibration adjustments needed]
```

## Step 6: Improvement Suggestions
For each gap or weak LP, provide:
- What specific evidence would strengthen this LP
- Example STAR story structure that would demonstrate the LP
- Data points or metrics that would add credibility
