---
name: "System Design Interview"
version: "1.0.0"
description: "Scalability, load balancing, caching, sharding, CDN, capacity estimation"
tags:
  - system-design
  - scalability
  - load-balancing
  - caching
  - sharding
  - capacity-planning
---

# System Design Interview

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie skalowalnych systemów (high-level architecture)
- Capacity estimation (traffic, storage, bandwidth)
- Wybór strategii caching, sharding, load balancing
- Przygotowanie do system design interview
- Ocena trade-offs architektonicznych (consistency vs availability)
- Projektowanie systemów o dużym ruchu (>10K RPS)

## Instrukcje

### System Design Framework (4 steps)

#### Step 1: Requirements Clarification (5 min)
- Functional: what does the system do? (core features only)
- Non-functional: scale, latency, availability, consistency
- Constraints: budget, team size, timeline
- Back-of-envelope estimation: users, QPS, storage, bandwidth

#### Step 2: High-Level Design (10 min)
```
Clients → Load Balancer → API Servers → Cache → Database
                                      → Message Queue → Workers
                                      → CDN (static assets)
```

#### Step 3: Deep Dive (20 min)
Focus on 2-3 most critical components. Discuss trade-offs.

#### Step 4: Wrap-Up (5 min)
Bottlenecks, monitoring, scaling plan, future improvements.

### Capacity Estimation Cheat Sheet
```
1 million users, 10% DAU = 100K DAU
100K DAU × 10 requests/day = 1M requests/day
1M / 86400 seconds ≈ 12 QPS (average)
Peak: 3-5× average ≈ 50 QPS

Storage: 100K users × 1KB profile = 100MB
         1M posts/day × 500B = 500MB/day ≈ 180GB/year
```

### Scaling Patterns

| Pattern | What | When |
|---------|------|------|
| Vertical scaling | Bigger machine | Quick fix, single DB |
| Horizontal scaling | More machines | Stateless services |
| Caching | Store hot data in memory | Read-heavy workloads |
| Sharding | Split data across DBs | Large datasets |
| CDN | Edge-cache static content | Global users |
| Message queue | Async processing | Decouple producers/consumers |
| Read replicas | Replicate DB for reads | Read-heavy, write-light |

### Caching Strategies

| Strategy | Description | Use Case |
|----------|-------------|----------|
| Cache-Aside | App checks cache, on miss reads DB and populates cache | General purpose |
| Write-Through | Write to cache and DB simultaneously | Strong consistency |
| Write-Behind | Write to cache, async write to DB | High write throughput |
| Read-Through | Cache fetches from DB on miss automatically | Transparent caching |

Cache invalidation approaches:
- **TTL**: expire after time (simple, eventual consistency)
- **Event-based**: invalidate on write event (consistent, more complex)
- **Version-based**: cache key includes version number

### Load Balancing
| Algorithm | Description | Best For |
|-----------|-------------|----------|
| Round Robin | Rotate through servers | Equal capacity servers |
| Weighted Round Robin | More traffic to stronger servers | Mixed capacity |
| Least Connections | Route to server with fewest active connections | Variable request duration |
| IP Hash | Same client → same server | Session affinity |
| Random | Random server selection | Simple, stateless |

### Database Sharding
```
Shard Key: user_id
Shard 1: user_id % 4 == 0  (users 0, 4, 8, ...)
Shard 2: user_id % 4 == 1  (users 1, 5, 9, ...)
Shard 3: user_id % 4 == 2  (users 2, 6, 10, ...)
Shard 4: user_id % 4 == 3  (users 3, 7, 11, ...)
```

Shard key selection criteria:
- High cardinality (many unique values)
- Even distribution (no hot shards)
- Query locality (most queries hit one shard)

### CDN Strategy
```
User → CDN Edge (cache hit?) → Origin Server
                    ↓ (cache miss)
              Fetch from origin → Cache at edge → Return to user
```

Cache at edge: static assets (JS, CSS, images), API responses (with short TTL), HTML pages (SSG).

### Common System Designs

| System | Key Challenges |
|--------|---------------|
| URL Shortener | Hash collision, read-heavy, analytics |
| Chat System | WebSocket, presence, message ordering |
| News Feed | Fan-out (push vs pull), ranking, caching |
| Rate Limiter | Token bucket, sliding window, distributed |
| Notification | Multi-channel, priority, dedup, scheduling |
| Search Engine | Inverted index, ranking, autocomplete |

## Przykłady

### Example: URL Shortener estimation
```
100M URLs/month = ~40 URLs/second
Read:Write ratio = 100:1 → 4000 reads/second
Storage: 100M × 500B = 50GB/month → 600GB/year
Cache: 20% hot URLs × 500B = 10GB (fits in memory)
```

### Example: High-level chat system
```
Clients ←WebSocket→ Chat Servers (stateful connections)
                        ↓
                   Message Queue (Kafka)
                        ↓
                   Message Store (Cassandra)
                        ↓
                   Push Notification Service
```

## Anty-wzorce

1. **No estimation**: jumping to design without understanding scale
2. **Over-engineering**: designing for 1B users when you have 1K
3. **Single point of failure**: every component should have redundancy
4. **Ignoring data model**: schema design drives everything else
5. **No caching strategy**: hitting DB for every request at scale
6. **Premature optimization**: optimize after measuring, not before
7. **Monolithic database at scale**: single DB can't handle unlimited traffic — shard or replicate
8. **No monitoring/alerting**: can't fix what you can't see
