# Design Patterns — GoF Summary

## Creational Patterns
| Pattern | Purpose | When to Use |
|---------|---------|-------------|
| **Singleton** | One instance globally | Config, logger, connection pool |
| **Factory Method** | Create objects without specifying class | Multiple product types, plugin systems |
| **Abstract Factory** | Create families of related objects | Cross-platform UI, themed components |
| **Builder** | Construct complex objects step by step | Objects with many optional params |
| **Prototype** | Clone existing objects | Expensive creation, object templates |

## Structural Patterns
| Pattern | Purpose | When to Use |
|---------|---------|-------------|
| **Adapter** | Convert interface to another | Legacy integration, third-party libs |
| **Bridge** | Separate abstraction from implementation | Multiple dimensions of variation |
| **Composite** | Tree structures of objects | File systems, UI components, menus |
| **Decorator** | Add behavior dynamically | Middleware, logging, caching wrappers |
| **Facade** | Simplified interface to complex subsystem | API gateways, service layers |
| **Flyweight** | Share common state between objects | Large number of similar objects |
| **Proxy** | Placeholder controlling access | Lazy loading, caching, access control |

## Behavioral Patterns
| Pattern | Purpose | When to Use |
|---------|---------|-------------|
| **Chain of Responsibility** | Pass request along handler chain | Middleware, event processing |
| **Command** | Encapsulate request as object | Undo/redo, queues, macros |
| **Iterator** | Sequential access without exposing internals | Collections, streams |
| **Mediator** | Centralize complex communication | Chat rooms, event buses |
| **Memento** | Capture and restore state | Undo, snapshots, checkpoints |
| **Observer** | Notify dependents of state changes | Event systems, pub/sub, reactive UI |
| **State** | Alter behavior when state changes | Workflows, game states, UI modes |
| **Strategy** | Interchangeable algorithms | Sorting, validation, pricing rules |
| **Template Method** | Define skeleton, defer steps to subclasses | Frameworks, hooks, lifecycle |
| **Visitor** | Add operations without modifying classes | AST processing, serialization |

## Modern Patterns (beyond GoF)
| Pattern | Purpose |
|---------|---------|
| **Repository** | Abstract data access layer |
| **Unit of Work** | Track changes, batch commits |
| **CQRS** | Separate read/write models |
| **Event Sourcing** | Store state as event sequence |
| **Circuit Breaker** | Prevent cascade failures |
| **Saga** | Distributed transaction management |
| **Outbox** | Reliable event publishing |
