# Day 28: Caching & Load Balancing

## Learning Objectives

By end of today you will:
- Understand what caching is and why it matters enormously
- Know the 4 main caching strategies and when to use each
- Understand cache eviction policies (LRU, LFU, TTL)
- Know how CDNs work
- Understand advanced load balancing techniques

---

## What is Caching?

A **cache** is a fast, temporary storage that holds copies of frequently accessed data. Instead of computing or fetching data every time, you check the cache first.

```
Without cache:                  With cache:
                                     Cache HIT (90% of requests)
User → App → DB (10 ms)         User → App → Cache (0.1 ms)
                                     Cache MISS (10% of requests)
                                 User → App → DB → Cache → User
```

**Why it matters:** If your database query takes 10ms and you get 1,000 requests/second, that's 10,000ms of DB work per second. If 90% hit cache (0.1ms), you only do 100 DB queries/second.

---

## Cache Hit Ratio

```
Cache Hit Ratio = Cache Hits / (Cache Hits + Cache Misses)
```

- Hit ratio > 99% is excellent
- Hit ratio < 80% means your cache isn't helping much
- Track this metric in production always

---

## 4 Caching Strategies

### Strategy 1: Cache-Aside (Lazy Loading) — Most Common

Application manages the cache. Read from cache; on miss, load from DB and populate cache.

```python
def get_user(user_id: str) -> dict:
    # 1. Check cache first
    cached = redis.get(f"user:{user_id}")
    if cached:
        return json.loads(cached)            # Cache HIT

    # 2. Cache MISS — load from database
    user = db.query("SELECT * FROM users WHERE id = ?", user_id)
    if not user:
        raise NotFoundError(user_id)

    # 3. Populate cache for next time (TTL = 1 hour)
    redis.setex(f"user:{user_id}", 3600, json.dumps(user))
    return user
```

**Pros:** Only caches what's actually used. Cache failure doesn't break the app.  
**Cons:** First request is slow (cache miss). Cache can be stale if DB updated externally.

---

### Strategy 2: Write-Through

Every write goes to cache AND database simultaneously.

```python
def update_user(user_id: str, data: dict) -> None:
    # Write to DB
    db.execute("UPDATE users SET ... WHERE id = ?", user_id, data)
    # Write to cache at the same time
    redis.setex(f"user:{user_id}", 3600, json.dumps(data))
```

**Pros:** Cache always has latest data (consistent).  
**Cons:** Every write is slower (two writes). Cache fills with data that may never be read.

---

### Strategy 3: Write-Behind (Write-Back)

Write to cache first, then asynchronously flush to database.

```
User → Write to Cache → Return immediately
             │
          (async, every 30s)
             ▼
           Database
```

**Pros:** Very fast writes.  
**Cons:** Data loss if cache fails before DB flush. Complex to implement.

---

### Strategy 4: Read-Through

Cache sits in front of DB. Application only ever talks to cache; cache talks to DB on miss.

```
User → Cache → (on miss) → DB
               Cache stores result
               Next request → Cache HIT
```

**Pros:** Simpler application code.  
**Cons:** First request always slow. Cache becomes a dependency.

---

## Cache Eviction Policies

When the cache is full, which item gets removed?

### LRU (Least Recently Used) — Most Popular

Remove the item that was accessed least recently.

```
Cache: [A(used 1s ago), B(used 5s ago), C(used 10s ago)]
New item D arrives, cache full → evict C

Python's OrderedDict or functools.lru_cache implements this.
```

### LFU (Least Frequently Used)

Remove the item that was accessed the fewest times.

```
Cache: [A(accessed 100x), B(accessed 5x), C(accessed 2x)]
New item D arrives → evict C
```

### TTL (Time to Live)

Items automatically expire after a set time.

```python
redis.setex("session:abc", 3600, user_data)   # expires in 1 hour
```

---

## Redis — The Most Popular Cache

Redis is an in-memory data structure store. It's not just a cache — it's also a:
- Message broker (Pub/Sub)
- Queue
- Rate limiter
- Session store

### Redis Data Types

```python
import redis
r = redis.Redis()

# String (most common)
r.set("key", "value")
r.setex("key", 3600, "value")   # with TTL
r.get("key")

# Hash (like a dict — perfect for user objects)
r.hset("user:1001", mapping={"name": "Alice", "age": "30"})
r.hget("user:1001", "name")
r.hgetall("user:1001")

# List (queue/stack)
r.lpush("queue", "task1")
r.rpop("queue")

# Set (unique items)
r.sadd("online_users", "user1", "user2")
r.sismember("online_users", "user1")   # True

# Sorted Set (leaderboard!)
r.zadd("leaderboard", {"Alice": 1500, "Bob": 1200, "Carol": 1800})
r.zrange("leaderboard", 0, 2, withscores=True, rev=True)  # top 3
```

### Rate Limiting with Redis

```python
def is_rate_limited(user_id: str, limit: int = 100, window: int = 60) -> bool:
    key   = f"rate:{user_id}"
    count = r.incr(key)
    if count == 1:
        r.expire(key, window)   # set expiry on first request
    return count > limit
```

---

## Cache Invalidation — The Hard Problem

> "There are only two hard things in Computer Science: cache invalidation and naming things." — Phil Karlton

### When does cache become stale?

```
1. User updates their profile → DB updated → Cache has old data
2. Admin deletes a product → DB deleted → Cache still has it
```

### Solutions

**1. TTL (Timeout-based):** Accept stale data for a limited time
```python
redis.setex("user:1001", 300, user_data)   # stale for max 5 minutes
```

**2. Explicit invalidation:** Delete from cache when data changes
```python
def update_user(user_id, data):
    db.update(user_id, data)
    redis.delete(f"user:{user_id}")   # invalidate cache
```

**3. Event-driven:** Publish change events, cache listener invalidates
```
DB Update → Message Queue → Cache Invalidator → Delete from Redis
```

---

## CDN (Content Delivery Network)

A **CDN** is a geographically distributed network of servers that caches static content close to users.

```
Without CDN:
  User in Chennai → Server in Mumbai (10ms)
  User in New York → Server in Mumbai (200ms) ← slow!

With CDN:
  User in New York → CDN edge in New York (5ms) ← fast!
  CDN fetches from origin once, serves cached copy to all users
```

### What to put on CDN

- Static assets: CSS, JavaScript, fonts
- Images and videos
- Downloadable files
- API responses (if cacheable)

### CDN Cache Control

```
Cache-Control: max-age=86400        # browser caches 1 day
Cache-Control: public, max-age=3600 # CDN + browser cache 1 hour
Cache-Control: no-cache             # must validate with server each time
Cache-Control: no-store             # never cache (sensitive data)
```

---

## Advanced Load Balancing

### Layer 4 vs Layer 7

| | L4 (Transport) | L7 (Application) |
|--|----------------|-----------------|
| Operates on | TCP/UDP packets | HTTP requests |
| Routing basis | IP + Port | URL, headers, cookies |
| Speed | Very fast | Slightly slower (must read payload) |
| Example | AWS NLB | AWS ALB, Nginx |
| Use case | Generic TCP | HTTP microservices |

### L7 Load Balancing Examples

```nginx
# Nginx — route by URL path
location /api/users {
    proxy_pass http://users_backend;
}

location /api/products {
    proxy_pass http://products_backend;
}

# Weighted round-robin
upstream users_backend {
    server server1.example.com weight=3;   # handles 3x more traffic
    server server2.example.com weight=1;
}
```

### Session Stickiness (Sticky Sessions)

```
Client → LB → always → Server A (has the user's session)
```

Problem: If Server A dies, that user's session is lost.  
Better solution: Store sessions in Redis — any server can handle any user.

---

## Putting It Together

### Read-Heavy System (e.g., news site)

```
User
  ↓
CDN (cache static pages, images)
  ↓
Load Balancer
  ↓
App Servers (stateless)
  ↓
Redis Cache (article content, user sessions)
  ↓
Database Read Replicas → Primary DB
```

### Write-Heavy System (e.g., analytics)

```
User event
  ↓
Load Balancer
  ↓
App Server
  ↓
Message Queue (Kafka — buffer writes)
  ↓
Workers (batch write to DB)
  ↓
ClickHouse / Cassandra (high write throughput)
```

---

## Summary

| Concept | Key Point |
|---------|-----------|
| Cache-Aside | Read cache → miss → DB → populate cache |
| Write-Through | Write DB + cache simultaneously |
| LRU eviction | Remove least recently used item |
| TTL | Items auto-expire; good for stale tolerance |
| CDN | Cache static content geographically |
| Redis | In-memory, many data types, subsecond latency |
| Cache invalidation | Hardest problem — use TTL + explicit deletes |

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase4_HLD_Intro/Day28_Caching_LoadBalancing
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up

**Day 29: Message Queues & APIs** — Kafka, RabbitMQ, async communication patterns, REST vs GraphQL, and API gateway design.
