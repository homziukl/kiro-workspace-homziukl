---
name: "Software Architecture"
version: "1.0.0"
description: "Clean Architecture, SOLID principles, hexagonal architecture, domain-driven design, event sourcing, CQRS, microservices patterns"
tags:
  - architecture
  - solid
  - ddd
  - cqrs
  - microservices
---

# Software Architecture

## Kiedy używać
- Projektowanie architektury nowego systemu
- Refaktoryzacja monolitu → microservices
- Decyzje architektoniczne (ADR — Architecture Decision Records)
- Implementacja DDD (Domain-Driven Design)
- Wybór między CQRS, Event Sourcing, CRUD

## Instrukcje
### SOLID Principles
1. Single Responsibility — klasa ma jeden powód do zmiany
2. Open/Closed — otwarta na rozszerzenie, zamknięta na modyfikację
3. Liskov Substitution — podtyp zastępuje typ bazowy bez łamania kontraktu
4. Interface Segregation — wiele małych interfejsów > jeden duży
5. Dependency Inversion — zależność od abstrakcji, nie od implementacji

### Clean Architecture (Uncle Bob)
```
Entities (domain) → Use Cases (application) → Adapters (interface) → Frameworks (infrastructure)
```
- Dependency Rule: zależności wskazują DO WEWNĄTRZ (frameworks → adapters → use cases → entities)
- Entities: business rules niezależne od frameworka
- Use Cases: application-specific business rules
- Adapters: controllers, presenters, gateways
- Frameworks: DB, web framework, external APIs

### Hexagonal Architecture (Ports & Adapters)
- Core domain w centrum — zero zależności od infrastruktury
- Ports: interfejsy definiowane przez domain (inbound: driving, outbound: driven)
- Adapters: implementacje portów (REST controller, DB repository, message queue)
- Testowanie: podmień adapter na mock/in-memory bez zmiany domain

### Domain-Driven Design (DDD)
- Bounded Context: granice modelu domenowego
- Aggregate: cluster of entities z jednym root
- Value Object: immutable, porównywany po wartości (nie po ID)
- Domain Event: coś co się wydarzyło w domenie
- Repository: abstrakcja dostępu do aggregate
- Ubiquitous Language: wspólny język biznes ↔ dev

### CQRS (Command Query Responsibility Segregation)
- Command: zmienia stan (write model)
- Query: odczytuje stan (read model)
- Oddzielne modele dla read i write — optymalizuj niezależnie
- Eventual consistency między write → read model

### Event Sourcing
- Stan = sekwencja zdarzeń (nie current state w DB)
- Append-only event store — nigdy nie usuwaj/modyfikuj zdarzeń
- Replay: odtwórz stan z event stream
- Snapshots: optymalizacja dla długich event streams
- Projekcje: materialized views z event stream

### Microservices Patterns
- API Gateway: single entry point, routing, auth
- Service Discovery: Consul, Eureka, Kubernetes DNS
- Circuit Breaker: Resilience4j, Polly — zapobiegaj cascade failures
- Saga Pattern: distributed transactions (choreography vs orchestration)
- Strangler Fig: stopniowa migracja z monolitu

## Przykłady
```
# Clean Architecture — folder structure
src/
  domain/           # Entities, Value Objects, Domain Events
  application/      # Use Cases, DTOs, Ports (interfaces)
  infrastructure/   # DB repositories, external APIs, message queues
  presentation/     # Controllers, CLI, GraphQL resolvers
```

## Anty-wzorce
- Big Ball of Mud — brak jasnej architektury
- Distributed Monolith — microservices z tight coupling
- Anemic Domain Model — logika w serwisach zamiast w entities
- Premature microservices — zacznij od modular monolith
- CQRS/Event Sourcing wszędzie — używaj tylko gdy complexity to uzasadnia
