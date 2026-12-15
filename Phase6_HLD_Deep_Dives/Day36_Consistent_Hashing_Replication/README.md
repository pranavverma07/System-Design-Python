# Day 36: Consistent Hashing & Replication

> Phase 6 goes one level deeper into the distributed-systems building blocks that every HLD answer leans on. Each day you **build the mechanism in Python**, small enough to understand and real enough to show the trade-offs.

---

## Part 1 — Why `hash(key) % N` breaks

Day 27 showed modulo sharding. Add a 5th server to 4 and most keys move:

```
key → hash % 4   vs   hash % 5     →  about 80% of keys change servers
```

For a cache that means a sudden 80% miss rate (a thundering herd onto the database). For a database it means moving 80% of the data.

## Part 2 — Consistent Hashing

Put servers and keys on the same **ring** of hash values (0 … 2³²−1). A key belongs to the **first server clockwise** from its hash.

```
            0
       S3 ●    ● k1  → S1
     k4 ●        ● S1
       S2 ●    ● k2  → S2 ... and so on
```

- Add a server: only keys between it and its predecessor move: about **1/N** of them
- Remove a server: only its keys move, to its successor

### Virtual nodes

With few servers, positions are uneven: one server may own 40% of the ring. Fix: each physical server gets **V virtual nodes** (`"S1#0"`, `"S1#1"`, …) spread around the ring. With V ≈ 100–200 the load evens out, and a server's load can be proportional to its capacity (give a big box more vnodes).

```python
import bisect, hashlib

class HashRing:
    def __init__(self, vnodes=100):
        self.vnodes = vnodes
        self._ring = []            # sorted hashes
        self._owner = {}           # hash -> server

    @staticmethod
    def _hash(s):
        return int(hashlib.md5(s.encode()).hexdigest(), 16)

    def add(self, server):
        for i in range(self.vnodes):
            h = self._hash(f"{server}#{i}")
            bisect.insort(self._ring, h)
            self._owner[h] = server

    def lookup(self, key):
        i = bisect.bisect(self._ring, self._hash(key)) % len(self._ring)
        return self._owner[self._ring[i]]
```

`bisect` makes lookup **O(log(N·V))**. Python's built-in `hash()` is randomized per process for strings — always use a stable hash (md5, sha1, murmur, xxhash) for anything distributed.

**Used by:** DynamoDB, Cassandra, Riak, Memcached clients (ketama), Discord, Akamai, load balancers (Maglev / ring hash).

---

## Part 3 — Replication

Copies of data on several machines for **durability**, **availability** and **read scale**.

### Leader–follower (primary–replica)

```
writes ──► Leader ──replication log──► Follower 1
                   └──────────────────► Follower 2
reads  ──► any node (maybe stale)
```

| Mode | Leader waits for | Durability | Latency |
|------|------------------|-----------|---------|
| Synchronous | all followers | best | worst (slowest follower) |
| Semi-sync | ≥ 1 follower | good | medium |
| Asynchronous | none | may lose recent writes on failover | best |

**Replication lag** causes anomalies:

| Anomaly | Example | Fix |
|---------|---------|-----|
| Read-your-writes | Post a comment, refresh, it's gone | Read from leader for a while after writing, or track the user's last-write version and only read replicas that have caught up |
| Monotonic reads | Refresh twice, comment appears then disappears | Pin a user to one replica |
| Consistent prefix | See an answer before its question | Keep causally related writes in one partition |

**Failover:** detect a dead leader (heartbeats), elect the most up-to-date follower, redirect writes. Danger: **split brain** (two leaders). Fencing tokens or consensus (Raft) prevent it.

### Multi-leader & leaderless

- **Multi-leader** (one per data centre): local writes, but conflicts need resolution (last-write-wins, CRDTs, app logic).
- **Leaderless** (Dynamo-style): the client writes to N replicas and reads from several.

---

## Part 4 — Quorums (N, W, R)

- **N** = replicas per key (usually the next N distinct servers on the ring)
- **W** = acks needed for a successful write
- **R** = replies needed for a read

If **W + R > N**, every read set overlaps every write set, so at least one replica in any read has the latest write. Pick the reply with the highest **version**.

| Config (N=3) | Behaviour |
|--------------|-----------|
| W=3, R=1 | fast reads, writes fail if any node is down |
| W=1, R=3 | fast writes, slow reads |
| W=2, R=2 | balanced, tolerates 1 failure for both |
| W=1, R=1 | fastest, **no** overlap guarantee (eventual consistency) |

**Read repair:** when a read sees a stale replica, write the newest value back to it.
**Hinted handoff:** if a replica is down, another node stores the write with a "hint" and forwards it later.
**Anti-entropy:** background Merkle-tree comparison fixes whatever is still divergent.

---

## Interview Script

> "I'll partition with consistent hashing and ~150 vnodes per node, so adding capacity moves about 1/N of the keys. Each key is replicated to the next 3 distinct nodes clockwise. With W=2 and R=2 we get overlap, so reads see the latest acknowledged write and we tolerate one node failure. Read repair and hinted handoff keep replicas converging."

---

## Key Takeaways

- Modulo sharding moves almost everything on resize; consistent hashing moves ~1/N
- Virtual nodes give balance and weighted capacity
- Replication trades latency for durability; lag creates user-visible anomalies with known fixes
- **W + R > N** gives overlapping quorums; versions decide the winner

---

## Exercises

```bash
cd Phase6_HLD_Deep_Dives/Day36_Consistent_Hashing_Replication
python practice.py
```

1. **HashRing** with virtual nodes, measured against modulo sharding
2. **Leader–follower replication** with lag and read-your-writes
3. **Quorum store** (N, W, R) with versions, failures and read repair

---

## Next Up
**Day 37: Distributed Transactions** — two-phase commit, sagas with compensations, the outbox pattern.
