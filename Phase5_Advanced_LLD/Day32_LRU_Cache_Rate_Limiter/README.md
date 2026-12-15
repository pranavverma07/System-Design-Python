# Day 32: LRU Cache & Rate Limiter — LLD

Two of the most frequently asked LLD interview questions. Both are small enough to code completely in 30–40 minutes, and both test whether you can pick the **right data structures** and wrap them in a **clean, extensible object design**.

---

## Learning Objectives

- Build an LRU cache with **O(1)** `get` and `put` from a hash map + doubly linked list
- Understand LFU and when it beats LRU
- Design a rate limiter with **pluggable algorithms** (Strategy) and per-client configuration
- Compare fixed window, sliding log, sliding window counter and token bucket
- Know what changes when these run on **many servers**

---

# Part 1 — LRU Cache

## Step 1 — Requirements

**Functional**
- `get(key)` → value or miss
- `put(key, value)` → insert or update
- Fixed capacity; when full, evict the **least recently used** key
- Both operations count as "use"

**Non-functional**
- `get` and `put` in **O(1)**
- Thread-safe (optional follow-up)
- Pluggable eviction policy (follow-up: LFU, FIFO)

## Step 2 — Why two data structures?

| Need | Structure | Cost |
|------|-----------|------|
| Find a key fast | Hash map `key → node` | O(1) |
| Know the recency order, move items, remove oldest | Doubly linked list | O(1) with a node reference |

A list alone needs O(n) to find/move an element. A dict alone doesn't know order (well — Python's `OrderedDict` *is* exactly dict + linked list, which is why Day 28 could use it. Interviewers usually want you to build it.)

```
 head (sentinel) <-> [most recent] <-> ... <-> [least recent] <-> tail (sentinel)
       map: { "a": node_a, "b": node_b, ... }
```

**Sentinel nodes** (dummy head and tail) remove every "is the list empty / is this the first node" special case.

## Step 3 — Classes

```python
class _Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key=None, value=None):
        self.key, self.value = key, value
        self.prev = self.next = None


class DoublyLinkedList:
    def __init__(self):
        self.head, self.tail = _Node(), _Node()     # sentinels
        self.head.next, self.tail.prev = self.tail, self.head
        self.size = 0

    def add_front(self, node):
        node.prev, node.next = self.head, self.head.next
        self.head.next.prev = node
        self.head.next = node
        self.size += 1

    def remove(self, node):
        node.prev.next, node.next.prev = node.next, node.prev
        self.size -= 1

    def pop_back(self):
        if self.size == 0:
            return None
        node = self.tail.prev
        self.remove(node)
        return node


class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self._map = {}
        self._list = DoublyLinkedList()

    def get(self, key):
        node = self._map.get(key)
        if node is None:
            return None
        self._list.remove(node)          # move to front = "most recently used"
        self._list.add_front(node)
        return node.value

    def put(self, key, value):
        node = self._map.get(key)
        if node:
            node.value = value
            self._list.remove(node)
            self._list.add_front(node)
            return
        if len(self._map) == self.capacity:
            evicted = self._list.pop_back()
            del self._map[evicted.key]   # why the node stores its key!
        node = _Node(key, value)
        self._list.add_front(node)
        self._map[key] = node
```

**Interview detail:** the node stores its own key so that, when you evict from the tail, you know which map entry to delete.

## Step 4 — Extending the design (the follow-up questions)

| Follow-up | Design answer |
|-----------|---------------|
| "Make eviction pluggable" | `Cache(storage, policy)` where `policy` is a Strategy with `on_access(key)`, `on_insert(key)`, `evict() -> key` |
| "Make it thread-safe" | One `threading.Lock` around get/put — both mutate the list (yes, even `get`) |
| "Add TTL" | Store `expires_at` in the node; treat expired as a miss (lazy) |
| "Distributed cache" | Shard keys with consistent hashing (Day 36); each shard runs its own LRU |

## LFU — Least *Frequently* Used

LRU's weakness: one big scan of rarely-used keys flushes your hot data. LFU evicts the key with the **fewest accesses** (ties → least recently used among them).

O(1) LFU uses **frequency buckets**:

```
key_map:   key -> (value, freq)
buckets:   freq -> OrderedDict of keys (in recency order)
min_freq:  smallest frequency currently present
```

- On access: move key from bucket `f` to bucket `f+1`; if bucket `f` emptied and `f == min_freq`, then `min_freq += 1`
- On insert: new key goes to bucket `1`, and `min_freq = 1`
- On evict: pop the oldest key from `buckets[min_freq]`

| Policy | Evicts | Good for | Weakness |
|--------|--------|----------|----------|
| LRU | Oldest access | General web traffic | Scans flush hot data |
| LFU | Fewest accesses | Stable popularity (CDN assets) | Old-but-once-hot items linger |
| FIFO | Oldest insert | Simplicity | Ignores usage completely |

---

# Part 2 — Rate Limiter

## Step 1 — Requirements

**Functional**
- `allow(client_id) → bool` (plus "retry after" info)
- Different limits per client tier (free: 10/min, pro: 1000/min)
- Algorithm can be changed without touching callers

**Non-functional**
- O(1) or O(log n) per check, low memory per client
- Accurate enough at window boundaries
- Works across many API servers (follow-up)

## Step 2 — The algorithms

| Algorithm | State per client | Accuracy | Allows bursts? |
|-----------|------------------|----------|----------------|
| **Fixed window** | count + window start | Up to 2× limit at the boundary | Yes (at edges) |
| **Sliding log** | timestamps of recent requests | Exact | No |
| **Sliding window counter** | current + previous window counts | Very good approximation | Smoothed |
| **Token bucket** (Day 28) | tokens + last refill time | Exact average rate | Yes, up to capacity |
| **Leaky bucket** | queue of requests, drained at fixed rate | Smooth output | No |

### Fixed window — the boundary problem

```
limit = 100 / minute
12:00:59  → 100 requests  (window 12:00 — allowed)
12:01:00  → 100 requests  (window 12:01 — allowed)
= 200 requests in 2 seconds
```

### Sliding log — exact but memory-hungry

Keep a deque of timestamps; drop those older than the window; allow if `len < limit`. Memory is O(limit) per client.

### Sliding window counter — the practical favourite

```
estimate = current_count + previous_count × (1 − elapsed_fraction_of_current_window)
```

Two integers per client, smooth at boundaries. Used by Cloudflare-style limiters.

## Step 3 — Object design

```python
from abc import ABC, abstractmethod

class RateLimitAlgorithm(ABC):
    @abstractmethod
    def allow(self, client_id: str) -> bool: ...


class FixedWindow(RateLimitAlgorithm):
    def __init__(self, limit, window_seconds, clock):
        self.limit, self.window, self.clock = limit, window_seconds, clock
        self._counts = {}                    # client -> (window_index, count)

    def allow(self, client_id):
        window_index = int(self.clock() // self.window)
        index, count = self._counts.get(client_id, (window_index, 0))
        if index != window_index:
            count = 0
        if count >= self.limit:
            return False
        self._counts[client_id] = (window_index, count + 1)
        return True


class RateLimiter:
    """Facade: picks the algorithm per client tier."""

    def __init__(self, tier_of, algorithms_by_tier):
        self._tier_of = tier_of                       # function: client -> tier
        self._algorithms = algorithms_by_tier         # tier -> RateLimitAlgorithm

    def allow(self, client_id):
        return self._algorithms[self._tier_of(client_id)].allow(client_id)
```

Patterns in play:
- **Strategy** — each algorithm behind `RateLimitAlgorithm`
- **Facade** — `RateLimiter` is the single entry point for the API layer
- **Dependency injection** — the clock is injected (testable!), tier lookup is injected

## Step 4 — Where does it run? (HLD bridge)

```
Client → API Gateway / Load Balancer → [Rate limiter] → App servers
                                            │
                                         Redis  (shared counters)
```

- **In-process** limiter: each of 10 servers allows 100/min → the client really gets 1000/min. Wrong.
- **Shared store** (Redis): `INCR key` + `EXPIRE` for fixed window, sorted sets for sliding log, or a Lua script for token bucket — atomic on the Redis side.
- **Response:** HTTP `429 Too Many Requests` with `Retry-After` and `X-RateLimit-Remaining` headers.
- **Fail open or fail closed?** If Redis is down, most APIs *allow* traffic (fail open) rather than take the whole product down.

---

## Key Takeaways

| Topic | Remember |
|-------|----------|
| LRU | dict + doubly linked list, sentinels, node stores its key |
| LFU | frequency buckets + `min_freq` for O(1) |
| Rate limiting | Algorithm is a Strategy; limits per tier are configuration |
| Boundaries | Fixed window allows 2× bursts; sliding approaches fix it |
| Distributed | Per-server counters multiply the limit — share state in Redis |

---

## Exercises

```bash
cd Phase5_Advanced_LLD/Day32_LRU_Cache_Rate_Limiter
python practice.py          # current exercise
python practice.py check
python practice.py hint
```

1. **LRU from scratch** — your own doubly linked list, no `OrderedDict`
2. **LFU cache in O(1)** — frequency buckets
3. **Pluggable rate limiter** — fixed window, sliding log and sliding window counter behind one interface, configured per tier

A complete reference implementation of both systems is in `solution.py`. Read it **after** you finish the exercises.

---

## Next Up
**Day 33: Movie Ticket Booking** — seat maps, temporary seat holds that expire, and making sure two people can never buy the same seat.
