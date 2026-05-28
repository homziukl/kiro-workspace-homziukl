---
name: "Process Mapping"
version: "1.0.0"
description: "Mapowanie procesów biznesowych: flowcharts, swimlane diagrams, value stream mapping, bottleneck identification"
tags:
  - process
  - mapping
  - flowchart
  - lean
  - operations
---

# Process Mapping

## Kiedy używać
- Dokumentowanie istniejących procesów (as-is)
- Projektowanie nowych procesów (to-be)
- Identyfikacja bottlenecks i waste
- Onboarding — wyjaśnianie jak rzeczy działają
- Process improvement initiatives (Kaizen, Six Sigma)
- Compliance documentation (SOC2, ISO)
- Automation opportunity identification

## Instrukcje

### Types of Process Maps
1. **Flowchart**: prosty flow z decision points (if/else)
2. **Swimlane Diagram**: flow z podziałem na role/zespoły
3. **Value Stream Map (VSM)**: flow z czasami (processing time, wait time, lead time)
4. **SIPOC**: Suppliers → Inputs → Process → Outputs → Customers
5. **BPMN**: Business Process Model and Notation (formal standard)
6. **Spaghetti Diagram**: physical movement/handoffs visualization

### Mermaid Flowchart Syntax
```mermaid
graph TD
    A[Start: Order Received] --> B{Valid Order?}
    B -->|Yes| C[Process Payment]
    B -->|No| D[Return to Customer]
    C --> E{Payment OK?}
    E -->|Yes| F[Pick & Pack]
    E -->|No| G[Notify Customer]
    F --> H[Quality Check]
    H --> I[Ship]
    I --> J[End: Delivered]
```

### Swimlane Diagram (Mermaid)
```mermaid
graph LR
    subgraph Customer
        A[Place Order] --> B[Receive Confirmation]
    end
    subgraph Sales
        A --> C[Validate Order]
        C --> D[Create Invoice]
    end
    subgraph Warehouse
        D --> E[Pick Items]
        E --> F[Pack & Ship]
    end
    F --> B
```

### Value Stream Mapping
- Processing Time (PT): czas aktywnej pracy na danym kroku
- Wait Time (WT): czas czekania między krokami (queue, approval, handoff)
- Lead Time (LT): PT + WT = total time from start to finish
- Process Efficiency = PT / LT × 100%
- Target: >25% efficiency (world-class: >50%)
- Takt Time: available time / customer demand (pace of production)

### VSM Metrics Table
| Step | PT | WT | Inventory | FTY |
|------|----|----|-----------|-----|
| Order Entry | 5 min | 2h | 50 orders | 95% |
| Validation | 10 min | 4h | 30 orders | 90% |
| Processing | 30 min | 1h | 20 orders | 98% |
| Shipping | 15 min | 8h | 100 orders | 99% |
| **Total** | **60 min** | **15h** | | **82.6%** |

Process Efficiency = 60 min / (60 min + 15h) = 6.25% ← significant improvement opportunity

### Bottleneck Identification
- Najdłuższy wait time = bottleneck
- WIP (Work In Progress) accumulation point = constraint
- Constraint theory (TOC): improve bottleneck first, everything else is secondary
- Five Focusing Steps: Identify → Exploit → Subordinate → Elevate → Repeat

### 8 Wastes (TIMWOODS — Lean)
1. **T**ransportation: unnecessary movement of materials/data
2. **I**nventory: excess WIP, unprocessed requests
3. **M**otion: unnecessary human movement/clicks
4. **W**aiting: idle time between steps
5. **O**verproduction: doing more than customer needs
6. **O**verprocessing: unnecessary steps, gold-plating
7. **D**efects: errors requiring rework
8. **S**kills: underutilized talent

### SIPOC Template
```
SIPOC for [Process Name]:
S (Suppliers): [Who provides inputs]
I (Inputs): [What is needed to start]
P (Process): Step 1 → Step 2 → Step 3 → Step 4 → Step 5
O (Outputs): [What is produced]
C (Customers): [Who receives outputs]
```

### Process Improvement Workflow
1. Map current state (as-is) with actual measurements
2. Identify waste and bottlenecks
3. Design future state (to-be) eliminating waste
4. Calculate improvement potential (time saved, cost reduced)
5. Create implementation plan with milestones
6. Measure results and iterate

## Przykłady
```
SIPOC for Order Fulfillment:
S: Customer, Supplier, Payment Provider
I: Order data, Inventory, Payment authorization
P: Receive → Validate → Pick → Pack → Ship → Deliver
O: Delivered package, Tracking info, Invoice
C: End customer, Finance team
```

```
Value Stream Summary:
Current State: Lead Time = 15.5h, PT = 60min, Efficiency = 6.4%
Future State:  Lead Time = 3h, PT = 45min, Efficiency = 25%
Improvement:   80% reduction in lead time, 25% reduction in processing time
```

## Anty-wzorce
- Zbyt szczegółowy diagram (>20 kroków — rozbij na sub-processes)
- Brak swimlanes (nie wiadomo kto co robi)
- Ignorowanie wait times (focus tylko na processing time)
- As-is map bez to-be (mapowanie bez celu improvement)
- Happy path only — nie mapuj tylko idealnego scenariusza, uwzględnij error paths
- Brak pomiarów — process map bez danych czasowych jest tylko obrazkiem
- Mapping w izolacji — zawsze angażuj ludzi którzy faktycznie wykonują proces
