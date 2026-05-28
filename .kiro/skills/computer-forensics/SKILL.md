---
name: "Computer Forensics"
version: "1.0.0"
description: "Digital forensics: disk imaging, file recovery, timeline analysis, chain of custody, evidence preservation, log analysis, memory forensics"
tags:
  - forensics
  - security
  - incident-response
  - evidence
---

# Computer Forensics

## Kiedy używać
- Analiza incydentów bezpieczeństwa (breach investigation)
- Odzyskiwanie skasowanych plików i danych
- Timeline analysis — rekonstrukcja sekwencji zdarzeń
- Memory forensics — analiza zrzutów pamięci RAM
- Log analysis — korelacja logów z wielu źródeł

## Instrukcje
### Evidence Preservation (Chain of Custody)
1. Dokumentuj każdy krok: kto, co, kiedy, gdzie
2. Twórz forensic image (bit-for-bit copy) PRZED analizą
3. Pracuj TYLKO na kopiach — nigdy na oryginale
4. Hashuj (SHA-256) każdy dowód dla integralności
5. Zapisuj chain of custody log

### Disk Imaging
- `dd if=/dev/sda of=image.raw bs=4M status=progress`
- `dc3dd` — forensic-grade dd z hashowaniem
- Weryfikuj: `sha256sum image.raw` vs oryginał

### Timeline Analysis
1. Zbierz timestamps: filesystem (MACB), logi, registry, browser history
2. Normalizuj timezone do UTC
3. Sortuj chronologicznie
4. Identyfikuj anomalie: gaps, clusters, impossible timestamps
5. Narzędzia: `plaso/log2timeline`, `Autopsy`, `Sleuth Kit`

### Memory Forensics
- Zrzut pamięci: `LiME` (Linux), `WinPmem` (Windows)
- Analiza: `Volatility 3` — procesy, connections, injected code
- Szukaj: running processes, network connections, loaded DLLs, encryption keys

### Log Analysis
- Centralizuj logi: syslog, auth.log, access.log, event logs
- Koreluj po timestamp i source IP
- Szukaj: failed logins, privilege escalation, lateral movement
- Narzędzia: `ELK Stack`, `Splunk`, `grep/awk` dla quick analysis

## Przykłady
```bash
# Create forensic disk image with hash verification
dc3dd if=/dev/sda of=evidence.raw hash=sha256 log=imaging.log

# Volatility 3 — list processes from memory dump
vol -f memory.raw windows.pslist

# Timeline from filesystem
fls -r -m "/" image.raw | mactime -b - > timeline.csv
```

## Anty-wzorce
- Analiza na oryginalnym nośniku (modyfikuje timestamps)
- Brak chain of custody documentation
- Ignorowanie volatile evidence (RAM) — zbieraj NAJPIERW
- Poleganie na jednym źródle dowodów
