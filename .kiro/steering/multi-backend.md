---
inclusion: manual
description: "Backend multi-service orchestration: API, DB, cache, queue"
---

# Multi-Backend — backend multi-service orchestration

## Workflow
1. Zidentyfikuj komponenty backendowe: API, database, cache, queue, auth
2. Dla każdego komponentu przypisz odpowiedniego agenta
3. Zdefiniuj interfejsy między komponentami (API contracts)
4. Implementuj komponenty równolegle
5. Integration testing — sprawdź współpracę komponentów
6. Deployment coordination — deploy w odpowiedniej kolejności

## Typowe scenariusze
- Nowy endpoint API + migracja bazy + cache invalidation
- Microservice communication (REST/gRPC/message queue)
- Background job processing (Celery/Bull/Sidekiq)
- Auth flow (login → token → refresh → logout)
