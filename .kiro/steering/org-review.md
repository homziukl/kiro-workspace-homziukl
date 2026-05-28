---
trigger: manual
command: "#org-review"
description: "Organizational structure analysis and optimization — span of control, team topologies, Conway's Law alignment"
globs: []
---

# Org Review

## Activation
User types `#org-review` to analyze and optimize organizational structure.

## Step 1: Context
Ask the user:
- Which organization/department is being reviewed?
- How many people in scope? (total headcount)
- What triggered this review? (growth, performance, strategy shift, M&A)
- What is the current structure? (functional, divisional, matrix, flat)
- Is there an org chart available?

## Step 2: Structure Analysis
Assess the current organization:
- **Span of control**: average direct reports per manager (target: 5-8)
- **Layers**: number of levels from IC to top leader (fewer = faster decisions)
- **Team sizes**: are teams right-sized? (5-9 for delivery teams)
- **Reporting clarity**: any dual reporting or unclear lines?
- **Role clarity**: are responsibilities well-defined? Any overlaps or gaps?

## Step 3: Alignment Check
Evaluate alignment with strategy and architecture:
- **Strategy alignment**: does the structure support the business strategy?
- **Conway's Law**: does the org match the desired system architecture?
- **Value stream alignment**: are teams organized around customer value?
- **Dependency analysis**: how many cross-team dependencies exist?
- **Cognitive load**: are any teams overloaded with too many domains?

## Step 4: Team Topologies Assessment
Map teams to the four fundamental types:
- Stream-aligned teams (deliver business value end-to-end)
- Platform teams (provide internal services)
- Enabling teams (coach and uplift capabilities)
- Complicated-subsystem teams (deep specialist knowledge)
- Check interaction modes: collaboration, X-as-a-Service, facilitating

## Step 5: Health Indicators
Score organizational health:
- Decision speed: how long from proposal to decision?
- Cross-team friction: how often are teams blocked by other teams?
- Employee engagement: survey scores, attrition rate, eNPS
- Delivery velocity: cycle time, deployment frequency
- Innovation: time spent on new vs maintenance work

## Step 6: Recommendations
Generate prioritized recommendations:
- Quick wins (no reorg needed): role clarifications, process changes
- Medium-term: team boundary adjustments, new enabling teams
- Strategic: full restructuring proposal with transition plan
- For each recommendation: rationale, impact, effort, risk

## Step 7: Report
Assemble org review report:
- Executive summary with key findings
- Current state analysis (structure, metrics, health)
- Gap analysis (current vs optimal)
- Recommendations with priority and timeline
- Transition considerations (communication, change management)
