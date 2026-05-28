---
name: "Redis Patterns"
version: "1.0.0"
description: "Caching strategies, pub/sub, streams, Lua scripting, data structures, cluster mode"
tags:
  - redis
  - caching
  - pub-sub
  - streams
  - lua
  - data-structures
  - cluster
---

# Redis Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie strategii cache'owania (cache-aside, write-through, write-behind)
- Implementacja pub/sub lub Redis Streams do event processing
- Wybór odpowiedniej struktury danych Redis (strings, hashes, sets, sorted sets, HyperLogLog)
- Pisanie Lua scripts dla atomowych operacji
- Konfiguracja Redis Cluster lub Sentinel dla HA
- Rozwiązywanie problemów z cache invalidation, stampede, eviction
- Pliki `**/redis/**`, `*.redis.*` aktywują ten skill

## Instrukcje

### Data Structures — When to Use What
| Structure | Use Case | Example |
|-----------|----------|---------|
| String | Simple cache, counters, flags | `SET user:42:name "Alice"`, `INCR page:views` |
| Hash | Object storage, partial updates | `HSET user:42 name "Alice" age 30` |
| List | Queues, recent items, timelines | `LPUSH queue:emails "msg1"`, `RPOP queue:emails` |
| Set | Tags, unique visitors, intersections | `SADD product:42:tags "electronics" "sale"` |
| Sorted Set | Leaderboards, rate limiting, scheduling | `ZADD leaderboard 9500 "player1"` |
| HyperLogLog | Cardinality estimation (unique counts) | `PFADD daily:visitors "user42"` — ~0.81% error |
| Stream | Event log, message queue (persistent) | `XADD orders * product "widget" qty 3` |
| Bitmap | Feature flags, daily active users | `SETBIT user:42:features 3 1` |

### Caching Strategies

**Cache-Aside (Lazy Loading)** — most common:
```typescript
async function getUser(id: string): Promise<User> {
  // 1. Check cache
  const cached = await redis.get(`user:${id}`);
  if (cached) return JSON.parse(cached);

  // 2. Cache miss → fetch from DB
  const user = await db.users.findById(id);

  // 3. Populate cache with TTL
  await redis.set(`user:${id}`, JSON.stringify(user), 'EX', 3600);
  return user;
}
```

**Write-Through** — write to cache and DB simultaneously:
```typescript
async function updateUser(id: string, data: Partial<User>): Promise<User> {
  const user = await db.users.update(id, data);
  await redis.set(`user:${id}`, JSON.stringify(user), 'EX', 3600);
  return user;
}
```

**Write-Behind (Write-Back)** — write to cache, async flush to DB:
```typescript
// Write to Redis immediately, batch flush to DB every 5 seconds
await redis.hset(`user:${id}`, data);
await redis.sadd('dirty:users', id);
// Background worker: read dirty set, flush to DB, clear dirty flag
```

### Cache Invalidation Patterns
```typescript
// Pattern 1: TTL-based — simple, eventual consistency
await redis.set(key, value, 'EX', 300); // 5 min TTL

// Pattern 2: Event-based — invalidate on write
async function updateProduct(id: string, data: Product) {
  await db.products.update(id, data);
  await redis.del(`product:${id}`);           // delete cache
  await redis.del('products:list');            // invalidate list cache
}

// Pattern 3: Tag-based — invalidate groups
await redis.sadd('tag:electronics', 'product:1', 'product:5');
// Invalidate all electronics products:
const keys = await redis.smembers('tag:electronics');
if (keys.length) await redis.del(...keys);
```

### Cache Stampede Prevention
When a popular key expires, many requests hit DB simultaneously:
```typescript
// Solution 1: Mutex lock
async function getWithLock(key: string, fetchFn: () => Promise<string>) {
  const cached = await redis.get(key);
  if (cached) return cached;

  const lockKey = `lock:${key}`;
  const acquired = await redis.set(lockKey, '1', 'NX', 'EX', 10);
  if (acquired) {
    const value = await fetchFn();
    await redis.set(key, value, 'EX', 3600);
    await redis.del(lockKey);
    return value;
  }
  // Wait and retry if lock not acquired
  await sleep(100);
  return getWithLock(key, fetchFn);
}

// Solution 2: Probabilistic early expiration
// Refresh cache before TTL expires with some probability
```

### Pub/Sub
```typescript
// Publisher
await redis.publish('orders', JSON.stringify({ orderId: '123', status: 'placed' }));

// Subscriber
const sub = redis.duplicate();
await sub.subscribe('orders');
sub.on('message', (channel, message) => {
  const order = JSON.parse(message);
  console.log(`Order ${order.orderId}: ${order.status}`);
});
```
⚠️ Pub/Sub is fire-and-forget — messages are lost if no subscriber is listening. Use Streams for persistence.

### Redis Streams (persistent event log)
```bash
# Producer: add event to stream
XADD orders * product "widget" quantity 3 customer "alice"

# Consumer group: distributed processing
XGROUP CREATE orders order-processors $ MKSTREAM
XREADGROUP GROUP order-processors worker-1 COUNT 10 BLOCK 5000 STREAMS orders >

# Acknowledge processed message
XACK orders order-processors 1234567890-0
```

```typescript
// Node.js consumer group
await redis.xgroupCreate('orders', 'processors', '$', { MKSTREAM: true });

while (true) {
  const messages = await redis.xreadgroup('processors', 'worker-1',
    { key: 'orders', id: '>' }, { COUNT: 10, BLOCK: 5000 });
  for (const msg of messages) {
    await processOrder(msg);
    await redis.xack('orders', 'processors', msg.id);
  }
}
```

### Lua Scripting (atomic operations)
```lua
-- Rate limiter: allow max 10 requests per minute per user
-- KEYS[1] = rate limit key, ARGV[1] = max requests, ARGV[2] = window (seconds)
local current = redis.call('INCR', KEYS[1])
if current == 1 then
  redis.call('EXPIRE', KEYS[1], ARGV[2])
end
if current > tonumber(ARGV[1]) then
  return 0  -- rate limited
end
return 1  -- allowed
```

```typescript
const rateLimitScript = `...`; // Lua script above
const allowed = await redis.eval(rateLimitScript, 1, `rate:${userId}`, 10, 60);
```

### Redis Cluster & Sentinel
```
Sentinel: automatic failover for master-replica setup (HA, not scaling)
Cluster: data sharding across multiple nodes (HA + horizontal scaling)
```

```typescript
// ioredis cluster connection
import Redis from 'ioredis';
const cluster = new Redis.Cluster([
  { host: 'node1', port: 6379 },
  { host: 'node2', port: 6379 },
  { host: 'node3', port: 6379 },
]);
```

⚠️ Cluster limitation: multi-key operations (MGET, transactions) only work if all keys are on the same shard. Use hash tags: `{user:42}:profile`, `{user:42}:settings` → same shard.

## Przykłady

### Example: Session store
```typescript
// Store session with 30-minute sliding expiration
await redis.hset(`session:${sessionId}`, { userId: '42', role: 'admin' });
await redis.expire(`session:${sessionId}`, 1800);
// On each request, refresh TTL
await redis.expire(`session:${sessionId}`, 1800);
```

### Example: Leaderboard with sorted sets
```typescript
await redis.zadd('leaderboard', 9500, 'player1');
await redis.zadd('leaderboard', 8200, 'player2');
// Top 10 players (highest score first)
const top10 = await redis.zrevrange('leaderboard', 0, 9, 'WITHSCORES');
// Player rank
const rank = await redis.zrevrank('leaderboard', 'player1'); // 0 = first place
```

### Example: Distributed lock (Redlock)
```typescript
import Redlock from 'redlock';
const redlock = new Redlock([redis], { retryCount: 3 });
const lock = await redlock.acquire(['lock:order:42'], 5000); // 5s TTL
try {
  await processOrder(42);
} finally {
  await lock.release();
}
```

## Anty-wzorce

1. **Using Redis as primary database**: Redis is a cache/store — use a real DB for source of truth
2. **No TTL on cache keys**: memory fills up → eviction kicks in unpredictably — always set TTL
3. **Large values (>1MB)**: Redis is single-threaded — large values block other operations
4. **KEYS command in production**: `KEYS *` scans entire keyspace and blocks — use `SCAN` instead
5. **No connection pooling**: creating new connections per request is expensive — use a pool
6. **Pub/Sub for critical messages**: messages are lost if subscriber is down — use Streams instead
7. **Ignoring cache stampede**: popular keys expiring simultaneously can overwhelm the DB
8. **No eviction policy**: default `noeviction` rejects writes when memory is full — set `allkeys-lru`
