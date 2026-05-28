---
name: "Threat Hunting with Sigma"
version: "1.0.0"
description: "Sigma detection rules: rule syntax, log sources, detection logic, false positive tuning, SIEM integration, threat intelligence correlation"
tags:
  - sigma
  - threat-hunting
  - detection
  - siem
  - security
---

# Threat Hunting with Sigma Rules

## Kiedy używać
- Tworzenie reguł detekcji zagrożeń (detection-as-code)
- Hunting specyficznych technik MITRE ATT&CK
- Konwersja reguł między SIEM-ami (Splunk, Elastic, Sentinel)
- Tuning false positives w istniejących regułach
- Korelacja threat intelligence z logami

## Instrukcje
### Sigma Rule Structure
```yaml
title: Descriptive Rule Name
id: unique-uuid
status: experimental | test | stable
description: What this rule detects
references:
  - https://attack.mitre.org/techniques/TXXXX/
author: Your Name
date: YYYY/MM/DD
tags:
  - attack.tactic_name
  - attack.tXXXX
logsource:
  category: process_creation | network_connection | file_event
  product: windows | linux | macos
  service: sysmon | security | audit
detection:
  selection:
    FieldName|modifier: value
  condition: selection
falsepositives:
  - Known legitimate use case
level: low | medium | high | critical
```

### Detection Logic
1. Selection: definiuj CO szukasz (field + value)
2. Filter: wyklucz known good (false positives)
3. Condition: łącz selections z `and`, `or`, `not`
4. Modifiers: `|contains`, `|startswith`, `|endswith`, `|re`, `|all`

### MITRE ATT&CK Mapping
- Mapuj każdą regułę na technikę ATT&CK
- Pokrywaj: Initial Access → Execution → Persistence → Privilege Escalation → Exfiltration
- Identyfikuj gaps w coverage

### False Positive Tuning
1. Deploy rule w trybie "alert only" (nie blokuj)
2. Zbierz FP przez 1-2 tygodnie
3. Dodaj filtry dla legitimate use cases
4. Re-deploy i monitoruj FP rate
5. Target: <5% false positive rate

## Przykłady
```yaml
title: Suspicious PowerShell Download Cradle
id: 3b6ab547-8ec2-4991-b9d2-2b06702a48d7
status: stable
description: Detects PowerShell download cradle patterns
logsource:
  category: process_creation
  product: windows
detection:
  selection:
    CommandLine|contains|all:
      - 'powershell'
      - 'downloadstring'
  filter:
    User|contains: 'SYSTEM'
    ParentImage|endswith: '\sccm.exe'
  condition: selection and not filter
falsepositives:
  - SCCM software deployment
  - Legitimate admin scripts
level: high
tags:
  - attack.execution
  - attack.t1059.001
```

## Anty-wzorce
- Reguły bez false positive tuning (alert fatigue)
- Brak MITRE ATT&CK mapping (trudno ocenić coverage)
- Zbyt szerokie selections (wysoki FP rate)
- Brak testowania reguł przed deployment
