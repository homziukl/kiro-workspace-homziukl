---
name: "n8n Workflows"
version: "1.0.0"
description: "n8n workflow automation: nodes, triggers, connections, error handling, deployment"
tags:
  - automation
  - n8n
  - workflows
  - integration
---

# n8n Workflows

## Kiedy używać
- Automatyzacja procesów biznesowych (no-code/low-code)
- Integracja między serwisami (Slack, Gmail, GitHub, Notion, etc.)
- Scheduled tasks (cron-like automation)
- Webhook-driven workflows
- Data transformation pipelines

## Instrukcje
1. **Architektura n8n:**
   - Workflow = graf nodes połączonych connections
   - Node = pojedyncza operacja (trigger, action, transform)
   - Trigger = start workflow (webhook, schedule, event)
   - Connection = przepływ danych między nodes
2. **Typy nodes:**
   - **Trigger nodes:** Webhook, Schedule (cron), Email trigger, App triggers
   - **Action nodes:** HTTP Request, Send Email, Slack, GitHub, Database
   - **Transform nodes:** Set, Function, IF, Switch, Merge, Split
   - **Flow control:** IF, Switch, Loop, Wait, Error Trigger
3. **Best practices:**
   - Jeden workflow = jeden proces biznesowy
   - Naming: opisowe nazwy nodes (`Filter Active Users`, nie `IF`)
   - Error handling: Error Trigger node + notification (Slack/email)
   - Sticky notes: dokumentuj logikę w workflow
   - Version control: export workflows jako JSON, trzymaj w git
4. **Error handling:**
   - Error Trigger node — łapie błędy z dowolnego node
   - Retry on fail — automatyczne ponowienie (z backoff)
   - Continue on fail — nie zatrzymuj workflow przy błędzie
   - Error workflow — osobny workflow do obsługi błędów
5. **Deployment:**
   - Self-hosted: Docker (`docker run -d n8n`)
   - n8n Cloud: managed hosting
   - Environment variables: credentials, URLs, config
   - Backup: regularny export workflows

### Workflow Template
```json
{
  "name": "New Lead Notification",
  "nodes": [
    {
      "name": "Webhook Trigger",
      "type": "n8n-nodes-base.webhook",
      "parameters": {
        "path": "new-lead",
        "httpMethod": "POST"
      }
    },
    {
      "name": "Format Message",
      "type": "n8n-nodes-base.set",
      "parameters": {
        "values": {
          "string": [
            {
              "name": "message",
              "value": "New lead: {{$json.name}} ({{$json.email}})"
            }
          ]
        }
      }
    },
    {
      "name": "Send to Slack",
      "type": "n8n-nodes-base.slack",
      "parameters": {
        "channel": "#sales",
        "text": "={{$json.message}}"
      }
    }
  ]
}
```

## Przykłady
```
Workflow 1: Daily Report
- Schedule Trigger (every day at 9:00 AM)
→ HTTP Request (fetch metrics from API)
→ Function (calculate summary)
→ Send Email (daily report to team)

Workflow 2: GitHub → Slack Notification
- GitHub Trigger (new PR opened)
→ IF (PR to main branch?)
  → Yes: Slack (notify #engineering)
  → No: do nothing

Workflow 3: Lead Enrichment
- Webhook (new lead from form)
→ HTTP Request (Clearbit API — enrich company data)
→ Google Sheets (add to spreadsheet)
→ Slack (notify #sales)
→ Gmail (send welcome email)
```

```javascript
// n8n Function node — custom logic
const items = $input.all();

const enriched = items.map(item => {
  const score = calculateLeadScore(item.json);
  return {
    json: {
      ...item.json,
      leadScore: score,
      priority: score > 80 ? 'hot' : score > 50 ? 'warm' : 'cold',
    }
  };
});

return enriched;

function calculateLeadScore(lead) {
  let score = 0;
  if (lead.company_size > 50) score += 30;
  if (lead.industry === 'tech') score += 20;
  if (lead.budget > 10000) score += 30;
  if (lead.timeline === 'this_quarter') score += 20;
  return score;
}
```

## Anty-wzorce
- Mega-workflow z 50+ nodes — podziel na mniejsze, połącz webhook-ami
- Brak error handling — workflow cicho failuje, nikt nie wie
- Hardcoded credentials w Function nodes — użyj n8n Credentials
- Brak testowania — testuj z sample data przed production
- Ignorowanie rate limits API — dodaj Wait nodes między batch calls
- Brak dokumentacji (sticky notes) — za miesiąc nie będziesz pamiętać logiki
