---
name: "GraphQL Patterns"
version: "1.0.0"
description: "Schema design, resolvers, subscriptions, federation, caching, and N+1 query prevention"
tags:
  - graphql
  - api
  - federation
  - apollo
  - schema-design
---

# GraphQL Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Projektujesz GraphQL schema (`.graphql`, `.gql` files)
- Implementujesz resolvers (query, mutation, subscription)
- Konfigurujesz Apollo Server/Client, Yoga, Pothos, Nexus
- Rozwiązujesz N+1 query problem z DataLoader
- Budujesz federated GraphQL (Apollo Federation, Schema Stitching)
- Optymalizujesz caching i performance

## Instrukcje

### Schema Design
1. Schema-first vs Code-first: schema-first (`.graphql` files) dla team collaboration, code-first (Pothos, Nexus) dla type safety
2. Naming: types PascalCase, fields camelCase, enums UPPER_SNAKE_CASE
3. Nullable by default w GraphQL — użyj `!` (non-null) świadomie: input fields often nullable, output fields often non-null
4. Connections pattern (Relay): `UserConnection { edges { node cursor } pageInfo { hasNextPage endCursor } }`
5. Input types: `input CreateUserInput { name: String!, email: String! }` — osobne od output types
6. Interfaces i Unions dla polimorfizmu: `interface Node { id: ID! }`, `union SearchResult = User | Post`
7. Custom scalars: `scalar DateTime`, `scalar JSON` — z walidacją
8. Deprecation: `@deprecated(reason: "Use newField instead")`

### Resolvers
1. Resolver chain: Query → Type → Field — każdy level może mieć resolver
2. Context: auth info, dataloaders, DB connection — przekazywany do każdego resolver
3. Parent/root argument: dane z parent resolver — używaj do resolve nested fields
4. Error handling: throw `GraphQLError` z extensions (code, status)
5. Authorization: middleware/directive `@auth(role: ADMIN)` lub w resolver logic
6. Field-level resolvers: lazy — resolve only requested fields
7. Resolver composition: middleware pattern dla cross-cutting concerns (logging, auth, validation)

### N+1 Prevention (DataLoader)
1. DataLoader batches individual loads into single query per tick
2. `new DataLoader(ids => db.users.findByIds(ids))` — batch function
3. Per-request DataLoader instances — nie global (cache isolation)
4. Caching: DataLoader cache per request, Redis/Memcached across requests
5. Priming: `loader.prime(id, value)` po mutation — update cache bez re-fetch

### Subscriptions
1. WebSocket transport: `graphql-ws` protocol (nie legacy `subscriptions-transport-ws`)
2. PubSub backend: Redis PubSub dla multi-instance, in-memory dla development
3. `subscribe` resolver zwraca AsyncIterator, `resolve` transformer formatuje dane
4. Filtering: `withFilter()` — subscribe only to relevant events
5. Authentication: connection params w WebSocket handshake
6. Scaling: Redis PubSub, Kafka, NATS dla distributed subscriptions

### Federation (Apollo Federation v2)
1. `@key(fields: "id")` — entity definition, resolvable across subgraphs
2. `extend type User @key(fields: "id")` — reference entity from another subgraph
3. `__resolveReference` — resolver dla entity references
4. `@shareable` — field can be resolved by multiple subgraphs
5. `@external`, `@requires`, `@provides` — cross-subgraph field dependencies
6. Router/Gateway: Apollo Router (Rust) lub Apollo Gateway (Node.js)
7. Subgraph composition: `rover supergraph compose` — validate schema compatibility

### Caching
1. HTTP caching: `Cache-Control` header z `@cacheControl(maxAge: 300)` directive
2. Persisted queries: hash query → send hash instead of full query (bandwidth + security)
3. Automatic Persisted Queries (APQ): client sends hash, server asks for full query if miss
4. Normalized cache (Apollo Client): `InMemoryCache` z `typePolicies`
5. CDN caching: GET requests z query params, `@cacheControl` hints
6. Response caching: `responseCachePlugin` w Apollo Server

## Przykłady

### Schema z Connections
```graphql
type Query {
  users(first: Int, after: String, filter: UserFilter): UserConnection!
}

input UserFilter {
  role: Role
  search: String
}

type UserConnection {
  edges: [UserEdge!]!
  pageInfo: PageInfo!
  totalCount: Int!
}

type UserEdge {
  node: User!
  cursor: String!
}

type User implements Node {
  id: ID!
  name: String!
  email: String!
  posts(first: Int, after: String): PostConnection!
}
```

### DataLoader setup
```typescript
// Create per-request dataloaders
function createLoaders(db: Database) {
  return {
    user: new DataLoader<string, User>(async (ids) => {
      const users = await db.users.findByIds([...ids]);
      const map = new Map(users.map(u => [u.id, u]));
      return ids.map(id => map.get(id) ?? new Error(`User ${id} not found`));
    }),
  };
}

// In resolver
const resolvers = {
  Post: {
    author: (post, _, { loaders }) => loaders.user.load(post.authorId),
  },
};
```

## Anty-wzorce

1. **N+1 queries**: resolver per item bez batching — fix: DataLoader dla every association
2. **Over-fetching w resolvers**: SELECT * zamiast requested fields — fix: use `info` argument, projection
3. **God queries**: single query returning entire object graph — fix: pagination, depth limiting, complexity analysis
4. **No query complexity limits**: allow arbitrarily deep/wide queries — fix: `graphql-query-complexity`, depth limit
5. **Mutations returning void**: `mutation { deleteUser(id: "1") }` returns nothing — fix: return affected entity or status
6. **Schema bez versioning**: breaking changes bez deprecation — fix: `@deprecated`, additive changes, sunset policy
7. **Auth w resolvers only**: no middleware, repeated auth checks — fix: directive `@auth`, middleware layer
8. **Subscriptions without filtering**: broadcast all events to all clients — fix: `withFilter()`, topic-based routing
