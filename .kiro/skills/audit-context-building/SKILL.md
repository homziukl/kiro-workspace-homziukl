---
name: "Audit Context Building"
version: "1.0.0"
description: "Build deep architectural context through ultra-granular code analysis for security audits. From Trail of Bits."
tags:
  - security
  - audit
  - architecture
  - trail-of-bits
---

# Audit Context Building (Trail of Bits)

## Kiedy używać
- Rozpoczynanie security audit nowego codebase
- Budowanie zrozumienia architektury przed variant analysis
- Mapowanie attack surface aplikacji
- Identyfikacja trust boundaries i data flow

## Instrukcje
1. Zmapuj architekturę:
   - Entry points (HTTP endpoints, CLI commands, message handlers)
   - Trust boundaries (user input → validation → business logic → database)
   - Data flow (skąd dane przychodzą, jak są transformowane, gdzie trafiają)
   - Authentication/authorization checkpoints
2. Zidentyfikuj krytyczne komponenty:
   - Auth/authz logic
   - Payment/financial processing
   - Data encryption/decryption
   - File upload/download
   - External API integrations
3. Zmapuj dependency graph:
   - Które moduły zależą od których
   - Shared state między komponentami
   - External dependencies i ich wersje
4. Dokumentuj findings w structured format

## Przykłady
```
Trust Boundary Map:
[User Browser] → [CDN] → [Load Balancer] → [API Gateway] → [Auth Middleware] → [Business Logic] → [Database]
                                                              ↑ TRUST BOUNDARY
```

## Anty-wzorce
- Rozpoczynanie auditu bez zrozumienia architektury
- Ignorowanie indirect data flow (np. przez cache, queue)
- Brak mapowania trust boundaries
