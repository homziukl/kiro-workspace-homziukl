---
name: "Distributed Systems"
version: "1.0.0"
description: "CAP theorem, consensus, distributed locking (Redlock), leader election, split-brain"
tags:
  - distributed-systems
  - cap-theorem
  - consensus
  - distributed-locking
  - leader-election
  - consistency
---

# Distributed Systems

## Kiedy używać
Aktywuj ten skill gdy:
- Projektowanie systemów rozproszonych (multi-node, multi-region)
- Wybór modelu consistency (strong, eventual, causal)
- Implementacja distributed locking (Redlock, ZooKeeper)
- Leader election i consensus algorithms
- Rozwiązywanie problemów split-brain
- Trade-offs CAP theorem w praktyce

## Instrukcje

### CAP Theorem
In a distributed system, you can only guarantee 2 of 3:
- **Consistency**: every read returns the most recent write
- **Availability**: every request gets a response (not error)
- **Partition tolerance**: system works despite network partitions

In practice, partitions happen — so you choose between CP and AP:
| Choice | Behavior During Partition | Examples |
|--------|--------------------------|----------|
| CP | Reject writes to maintain consistency | ZooKeeper, etcd, HBase |
| AP | Accept writes, resolve conflicts later | Cassandra, DynamoDB, CouchDB |

### Consistency Models
| Model | Guarantee | Latency | Use Case |
|-------|-----------|---------|----------|
| Strong | Read always returns latest write | High | Banking, inventory |
| Eventual | Reads may be stale, converge over time | Low | Social feeds, analytics |
| Causal | Respects cause-effect ordering | Medium | Chat, collaboration |
| Read-your-writes | You see your own writes immediately | Medium | User profiles |

### Distributed Locking

#### Redlock Algorithm (Redis)
```typescript
// Acquire lock on N/2+1 Redis instances
async function acquireLock(resource: string, ttl: number): Promise<Lock | null> {
  const startTime = Date.now();
  let acquired = 0;

  for (const instance of redisInstances) {
    const ok = await instance.set(resource, lockValue, 'NX', 'PX', ttl);
    if (ok) acquired++;
  }

  const elapsed = Date.now() - startTime;
  const validityTime = ttl - elapsed;

  if (acquired >= Math.floor(redisInstances.length / 2) + 1 && validityTime > 0) {
    return { resource, value: lockValue, validityTime };
  }

  // Failed — release all
  await releaseLock(resource);
  return null;
}
```

Rules:
- TTL must be long enough for the operation but short enough to recover from failures
- Always release lock when done (even on error)
- Use fencing tokens to prevent stale lock holders from making changes

#### Leader Election
```
Node A: "I'm the leader" (lease: 30s)
Node B: "Leader exists, I'm follower"
Node C: "Leader exists, I'm follower"

If Node A fails → lease expires → Node B or C acquires leadership
```

Tools: etcd (Raft), ZooKeeper (ZAB), Consul.

### Split-Brain Problem
When network partition causes two groups to each think they're the leader:
```
[Node A, Node B] ←✗→ [Node C, Node D, Node E]
  "We're the cluster"    "We're the cluster"
```

Solutions:
- **Quorum**: require majority (N/2+1) to make decisions — minority side stops
- **Fencing**: use monotonically increasing tokens — stale leader's writes rejected
- **STONITH**: Shoot The Other Node In The Head — force-kill the minority partition

### Consensus Algorithms
| Algorithm | Used By | Approach |
|-----------|---------|----------|
| Raft | etcd, Consul | Leader-based, log replication |
| Paxos | Google Chubby | Proposer-acceptor-learner |
| ZAB | ZooKeeper | Atomic broadcast |
| Gossip | Cassandra, Consul | Epidemic protocol for membership |

### Replication Strategies
| Strategy | Consistency | Availability | Latency |
|----------|-------------|--------------|---------|
| Synchronous | Strong | Lower (wait for replicas) | Higher |
| Asynchronous | Eventual | Higher | Lower |
| Semi-synchronous | Bounded staleness | Medium | Medium |

### Clock and Ordering
- **Wall clock**: unreliable across nodes (NTP drift)
- **Logical clock (Lamport)**: partial ordering of events
- **Vector clock**: causal ordering, detect conflicts
- **Hybrid Logical Clock**: combines wall clock + logical for bounded staleness

## Przykłady

### Example: Distributed counter
```
Problem: 3 nodes each increment a counter
Node A: counter = 5 → 6
Node B: counter = 5 → 6  (concurrent, same base)
Expected: 7, Got: 6 (lost update)

Solution 1: Centralized lock (simple but bottleneck)
Solution 2: CRDT counter (conflict-free, eventually consistent)
Solution 3: Consensus (Raft) for linearizable counter
```

### Example: Choosing consistency for different features
```
User authentication → Strong consistency (CP)
Product catalog     → Eventual consistency (AP)
Shopping cart       → Session consistency (read-your-writes)
Order placement     → Strong consistency (CP)
Product reviews     → Eventual consistency (AP)
```

## Anty-wzorce

1. **Assuming network is reliable**: design for partitions, timeouts, and retries
2. **Using wall clocks for ordering**: clocks drift — use logical or vector clocks
3. **No fencing tokens**: stale lock holders can corrupt data
4. **Distributed locks without TTL**: node crash = permanent lock — always set expiry
5. **Ignoring split-brain**: two leaders = data corruption — implement quorum
6. **Strong consistency everywhere**: unnecessary latency — use eventual where acceptable
7. **No idempotency**: retries cause duplicate operations in distributed systems
8. **Synchronous replication across regions**: latency kills performance — use async with conflict resolution
