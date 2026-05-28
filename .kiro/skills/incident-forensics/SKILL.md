---
name: "Incident Forensics"
version: "1.0.0"
description: "Log analysis, timeline reconstruction, IOC identification, incident report writing"
tags:
  - forensics
  - incident
  - security
  - logs
  - investigation
  - ioc
---

# Incident Forensics

## Kiedy używać
Aktywuj ten skill gdy:
- Wykryto naruszenie bezpieczeństwa i potrzebna jest analiza
- Analiza logów w celu rekonstrukcji timeline incydentu
- Identyfikacja Indicators of Compromise (IOC)
- Tworzenie raportu z incydentu bezpieczeństwa
- Post-incident review i lessons learned

## Instrukcje

### Incident Response Phases (NIST)
```
1. Preparation → policies, tools, training, playbooks
2. Detection & Analysis → identify, classify, prioritize
3. Containment → stop the bleeding, preserve evidence
4. Eradication → remove the threat, patch vulnerabilities
5. Recovery → restore systems, verify integrity
6. Lessons Learned → post-incident review, improve defenses
```

### Evidence Collection Priority
Collect in order of volatility (most volatile first):
1. **Memory** (RAM dumps) — running processes, network connections, encryption keys
2. **Network traffic** — active connections, DNS queries, packet captures
3. **Running processes** — process list, open files, loaded modules
4. **Disk** — filesystem, logs, artifacts, deleted files
5. **External logs** — cloud provider logs, CDN logs, third-party service logs

### Log Analysis Patterns
```bash
# Find failed login attempts
grep "Failed password" /var/log/auth.log | awk '{print $11}' | sort | uniq -c | sort -rn

# Find unusual outbound connections
netstat -an | grep ESTABLISHED | awk '{print $5}' | sort | uniq -c | sort -rn

# Search for suspicious file modifications (last 24h)
find / -mtime -1 -type f -name "*.php" 2>/dev/null

# CloudWatch Logs Insights — failed API calls
fields @timestamp, userIdentity.arn, errorCode, eventName
| filter errorCode != ""
| sort @timestamp desc
| limit 100
```

### Timeline Reconstruction Template
```markdown
## Incident Timeline — [Incident ID]

| Timestamp (UTC)     | Source        | Event                                    | Severity |
|---------------------|---------------|------------------------------------------|----------|
| 2024-01-15 02:15:00 | WAF logs      | Spike in SQL injection attempts from IP X| Info     |
| 2024-01-15 02:18:30 | App logs      | Successful auth bypass on /api/admin     | Critical |
| 2024-01-15 02:19:00 | DB logs       | Bulk SELECT on users table               | Critical |
| 2024-01-15 02:22:00 | Network logs  | 50MB data exfiltration to external IP    | Critical |
| 2024-01-15 02:25:00 | Alert system  | Anomaly detection triggered              | High     |
| 2024-01-15 02:30:00 | SOC           | Incident declared, containment started   | —        |
```

### IOC (Indicators of Compromise) Categories
- **Network**: suspicious IPs, domains, URLs, unusual DNS queries
- **Host**: malicious files (hashes), registry changes, scheduled tasks
- **Email**: phishing sender addresses, malicious attachment hashes
- **Behavioral**: unusual login times, privilege escalation, data exfiltration patterns

### IOC Documentation Format
```markdown
## IOC Report — [Incident ID]

### Network IOCs
| Type   | Value                    | Context                    |
|--------|--------------------------|----------------------------|
| IP     | 203.0.113.42             | C2 server, exfiltration    |
| Domain | evil-cdn.example.com     | Malware download source    |
| URL    | /api/v1/export?all=true  | Data exfiltration endpoint |

### File IOCs
| Hash (SHA-256)                          | Filename      | Context          |
|-----------------------------------------|---------------|------------------|
| a1b2c3d4e5f6...                         | backdoor.php  | Web shell        |
| f6e5d4c3b2a1...                         | update.exe    | Malware dropper  |
```

### Incident Report Structure
```markdown
# Security Incident Report — [ID]

## Executive Summary
[2-3 sentences: what happened, impact, current status]

## Incident Details
- Detection time: [when first detected]
- Declaration time: [when incident was declared]
- Resolution time: [when fully resolved]
- Severity: Critical / High / Medium / Low
- Type: Data breach / Malware / Unauthorized access / DDoS / Insider threat

## Timeline
[Chronological events from detection to resolution]

## Impact Assessment
- Data affected: [types, volume, sensitivity]
- Systems affected: [list of compromised systems]
- Users affected: [number, categories]
- Business impact: [downtime, financial, reputational]

## Root Cause
[Technical root cause with evidence]

## Containment & Remediation
[Actions taken to stop and fix the issue]

## Lessons Learned
[What went well, what didn't, what to improve]

## Action Items
| # | Action                    | Owner    | Deadline   | Status |
|---|---------------------------|----------|------------|--------|
| 1 | Patch vulnerability X     | DevOps   | 2024-01-20 | Done   |
| 2 | Rotate compromised keys   | Security | 2024-01-16 | Done   |
| 3 | Implement WAF rule for Y  | Security | 2024-01-25 | Open   |
```

## Przykłady

### Example: Detecting unauthorized data access
```
Scenario: Unusual database query volume detected at 2 AM

Investigation steps:
1. Check application logs → identify the user/session making queries
2. Check auth logs → was the session legitimate? (IP, device, MFA)
3. Check query logs → what data was accessed? (tables, volume)
4. Check network logs → was data exfiltrated? (outbound traffic)
5. Check for persistence → new accounts, modified permissions, backdoors

Finding: Compromised API key used from foreign IP to bulk-export user data.
```

## Anty-wzorce

1. **Destroying evidence**: rebooting servers or deleting logs before forensic collection
2. **Alerting the attacker**: making visible changes before containment is ready
3. **Incomplete timeline**: gaps in the timeline lead to missed attack vectors
4. **No chain of custody**: evidence must be documented and preserved for legal proceedings
5. **Blame culture**: focus on fixing the system, not blaming individuals
6. **Skipping lessons learned**: the most valuable part of incident response is improving defenses
