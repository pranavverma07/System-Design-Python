# Day 30: End-to-End System Design — URL Shortener

## Congratulations — You've Reached the Final Day!

Today you'll design a complete production system — URL Shortener — applying everything you've learned in the entire bootcamp. This is exactly the kind of problem asked in system design interviews at Google, Amazon, Meta, and every other top tech company.

---

## Problem Statement

Design a URL Shortening Service (like bit.ly) with:

**Functional Requirements:**
- Given a long URL, generate a short URL (e.g., `https://short.ly/abc123`)
- Given a short URL, redirect to the original long URL
- Users can optionally choose a custom alias
- URLs expire after a configurable time period
- Track click analytics (total clicks, per day, by geography)

**Non-Functional Requirements:**
- 100M URLs shortened per day
- Read-heavy: 100:1 read-to-write ratio (10B redirects/day)
- High availability (99.99% uptime)
- Redirect latency < 10ms

---

## Step 1 — Estimate Scale

Before designing, always do math.

```
Writes:
  100M URLs / day = 100M / 86,400 ≈ 1,160 writes/second

Reads (100:1 ratio):
  10B reads / day = 10B / 86,400 ≈ 115,700 reads/second

Storage:
  Each URL: 500 bytes average
  100M URLs/day × 5 years = 182B URLs
  182B × 500 bytes = 91 TB storage (manageable)

Bandwidth:
  Writes: 1,160 × 500 bytes = 580 KB/s
  Reads:  115,700 × 500 bytes = 58 MB/s (reads are lightweight redirects)

Cache:
  80/20 rule: 20% of URLs = 80% of traffic
  Cache top 20% of daily URLs: 100M × 20% × 500 bytes = 10 GB/day
  → Redis cluster, fully cacheable
```

---

## Step 2 — LLD First (Classes & Design)

### Core Entities

```python
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Optional


class URLStatus(Enum):
    ACTIVE  = auto()
    EXPIRED = auto()
    DELETED = auto()


@dataclass
class ShortenedURL:
    short_code:   str
    long_url:     str
    user_id:      Optional[str]
    created_at:   datetime
    expires_at:   Optional[datetime]
    status:       URLStatus = URLStatus.ACTIVE
    click_count:  int = 0

    def is_expired(self) -> bool:
        if self.expires_at is None:
            return False
        return datetime.utcnow() > self.expires_at

    def is_active(self) -> bool:
        return self.status == URLStatus.ACTIVE and not self.is_expired()


@dataclass
class ClickEvent:
    short_code:  str
    timestamp:   datetime
    ip_address:  str
    user_agent:  str
    country:     str = ""
```

### Short Code Generation — Key Design Decision

How do you generate `abc123`?

**Option 1: MD5 Hash (bad)**
```python
import hashlib
md5 = hashlib.md5(long_url.encode()).hexdigest()
short_code = md5[:6]  # collision risk, not unique
```

**Option 2: Base62 encoding of auto-increment ID (best)**
```python
BASE62 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"

def encode(num: int) -> str:
    """Encode integer ID to Base62 string."""
    if num == 0:
        return BASE62[0]
    result = []
    while num:
        result.append(BASE62[num % 62])
        num //= 62
    return "".join(reversed(result))

def decode(code: str) -> int:
    """Decode Base62 string to integer ID."""
    result = 0
    for ch in code:
        result = result * 62 + BASE62.index(ch)
    return result

# Example: ID 1,000,000 → "4c92" (only 4 chars!)
# 62^6 = 56 billion unique codes with 6 chars
```

**Why Base62?**
- 62 characters (0-9, A-Z, a-z) — URL safe, no special chars
- 6 characters → 62^6 = 56 billion unique codes
- Guaranteed unique (based on auto-increment ID)
- Short and readable

**Option 3: Custom alias**
```python
def create_url(long_url: str, custom_alias: Optional[str] = None) -> str:
    if custom_alias:
        if self._url_exists(custom_alias):
            raise ValueError(f"Alias '{custom_alias}' already taken")
        short_code = custom_alias
    else:
        unique_id  = self._get_next_id()
        short_code = encode(unique_id)
    # store in DB
    return f"https://short.ly/{short_code}"
```

### Service Layer

```python
class URLShortenerService:
    def __init__(self, db: URLRepository, cache: CacheService,
                 analytics: AnalyticsService):
        self._db        = db
        self._cache     = cache
        self._analytics = analytics

    def shorten(self, long_url: str, user_id: str = None,
                custom_alias: str = None,
                expiry_days: int = None) -> ShortenedURL:
        # Validate URL
        if not self._is_valid_url(long_url):
            raise ValueError("Invalid URL")

        # Check if already shortened (deduplication)
        existing = self._db.find_by_long_url(long_url)
        if existing and existing.is_active():
            return existing

        # Generate short code
        if custom_alias:
            if self._db.find_by_code(custom_alias):
                raise ValueError(f"Alias '{custom_alias}' already taken")
            code = custom_alias
        else:
            unique_id = self._db.get_next_id()
            code = encode(unique_id)

        expires = (datetime.utcnow() + timedelta(days=expiry_days)
                   if expiry_days else None)

        url = ShortenedURL(
            short_code=code,
            long_url=long_url,
            user_id=user_id,
            created_at=datetime.utcnow(),
            expires_at=expires
        )
        self._db.save(url)
        self._cache.set(code, url)   # warm cache immediately
        return url

    def redirect(self, short_code: str, ip: str, user_agent: str) -> str:
        # 1. Check cache first (most requests end here)
        url = self._cache.get(short_code)
        if not url:
            # 2. Cache miss → check DB
            url = self._db.find_by_code(short_code)
            if url:
                self._cache.set(short_code, url)

        if not url or not url.is_active():
            raise NotFoundException(short_code)

        # 3. Record click (async — don't slow down redirect)
        self._analytics.record_click_async(
            ClickEvent(short_code, datetime.utcnow(), ip, user_agent)
        )

        return url.long_url

    def _is_valid_url(self, url: str) -> bool:
        return url.startswith(("http://", "https://"))
```

---

## Step 3 — HLD Architecture

### Read Path (the critical path — must be < 10ms)

```
User → DNS → CDN (if page) → Load Balancer → Redirect Service → Redis Cache
                                                  ↓ (cache miss, ~1% of requests)
                                               PostgreSQL (read replica)
```

**At 115,700 reads/second:**
- Redis can handle 100K+ ops/second per node → 2-3 Redis nodes sufficient
- Cache hit rate target: 99%+ (80/20 rule — popular URLs heavily cached)
- Only ~1,157 requests/second hit the DB (easily handled by read replicas)

### Write Path (1,160 writes/second)

```
User → Load Balancer → URL Shortener API → ID Generator Service
                                         → PostgreSQL (write to primary)
                                         → Redis (warm cache)
```

### Analytics Path (async — don't slow redirects)

```
Redirect happens → Publish event to Kafka → Analytics Consumer
                                           → Writes to ClickHouse (analytics DB)
                                           → Aggregations (per-hour, per-day)
```

---

## Step 4 — Database Schema

### PostgreSQL (primary store)

```sql
-- URL table
CREATE TABLE urls (
    id          BIGSERIAL PRIMARY KEY,
    short_code  VARCHAR(10)  UNIQUE NOT NULL,
    long_url    TEXT         NOT NULL,
    user_id     UUID,
    created_at  TIMESTAMP    DEFAULT NOW(),
    expires_at  TIMESTAMP,
    status      VARCHAR(10)  DEFAULT 'ACTIVE',
    click_count BIGINT       DEFAULT 0
);

CREATE INDEX idx_urls_short_code ON urls(short_code);        -- redirect lookups
CREATE INDEX idx_urls_long_url   ON urls(MD5(long_url));     -- deduplication
CREATE INDEX idx_urls_user_id    ON urls(user_id);           -- user's links
CREATE INDEX idx_urls_expires    ON urls(expires_at)         -- cleanup job
    WHERE expires_at IS NOT NULL;

-- Analytics (hot path — high write volume)
-- Use ClickHouse or Cassandra instead
CREATE TABLE clicks (
    short_code  VARCHAR(10),
    clicked_at  TIMESTAMP,
    ip_address  INET,
    country     VARCHAR(2),
    user_agent  TEXT
) PARTITION BY RANGE (clicked_at);  -- partition by month for cleanup
```

### Redis Schema

```
Key: "url:{short_code}"
Value: JSON blob of ShortenedURL
TTL: 24 hours (refresh on access)

Key: "counter:{short_code}:clicks"
Value: int (increment on each click, flush to DB hourly)
TTL: 1 hour
```

---

## Step 5 — ID Generation at Scale

**Problem:** How do 10 application servers generate unique auto-increment IDs without stepping on each other?

**Solution: ID Generator Service (like Twitter Snowflake)**

```
64-bit ID = [timestamp (41 bits)] [machine_id (10 bits)] [sequence (12 bits)]

- timestamp: milliseconds since epoch → sortable
- machine_id: which server generated this
- sequence: 4096 IDs per millisecond per machine

Total: 1024 machines × 4096 IDs/ms = 4M IDs/ms = 4B IDs/second
```

**Simpler alternative:** Use PostgreSQL SEQUENCE (sufficient at our scale):
```sql
CREATE SEQUENCE url_id_seq START 1;
SELECT nextval('url_id_seq');  -- always unique, fast
```

---

## Step 6 — Deep Dives

### Deep Dive 1: Cache Strategy

```
On shorten:    write to DB + write to Redis (TTL=24h)
On redirect:   check Redis → hit → redirect + incr counter async
                           → miss → DB → Redis → redirect

Cache eviction: LRU, max 10GB RAM
Hot URL refresh: any cache hit resets TTL to 24h
```

### Deep Dive 2: URL Expiration

```python
# Cleanup job runs nightly
def cleanup_expired_urls():
    expired = db.query(
        "SELECT id FROM urls WHERE expires_at < NOW() AND status = 'ACTIVE'"
    )
    for url in expired:
        db.execute("UPDATE urls SET status = 'EXPIRED' WHERE id = ?", url.id)
        redis.delete(f"url:{url.short_code}")
```

### Deep Dive 3: Analytics

```
Click event → Kafka topic "url-clicks"
  → Analytics Consumer (Flink/Spark):
      - Count clicks per URL per hour
      - Count by country
      - Count by device type
  → ClickHouse (analytics DB, fast aggregations)
  
Dashboard query:
  SELECT date_trunc('day', clicked_at), count(*)
  FROM clicks
  WHERE short_code = 'abc123'
  GROUP BY 1
  ORDER BY 1
```

### Deep Dive 4: Rate Limiting (prevent abuse)

```python
# Per-IP: max 100 shortens/hour
# Per-user: max 1000 shortens/day

def check_rate_limit(ip: str, user_id: str = None) -> None:
    # IP-based
    ip_key   = f"rate:ip:{ip}:{int(time.time() // 3600)}"
    ip_count = redis.incr(ip_key)
    if ip_count == 1:
        redis.expire(ip_key, 3600)
    if ip_count > 100:
        raise RateLimitExceeded("Too many requests from this IP")

    # User-based
    if user_id:
        user_key   = f"rate:user:{user_id}:{date.today()}"
        user_count = redis.incr(user_key)
        if user_count == 1:
            redis.expire(user_key, 86400)
        if user_count > 1000:
            raise RateLimitExceeded("Daily limit exceeded")
```

---

## Full Architecture Diagram

```
                    ┌─────────────────────────────────┐
                    │           CLIENTS                │
                    │   Browser / Mobile App / API     │
                    └─────────────┬───────────────────┘
                                  │ HTTPS
                                  ▼
                    ┌─────────────────────────────────┐
                    │         DNS + CDN               │
                    │   (static pages, cached links)  │
                    └─────────────┬───────────────────┘
                                  │
                                  ▼
                    ┌─────────────────────────────────┐
                    │        LOAD BALANCER            │
                    │      (AWS ALB / Nginx)          │
                    └──────┬──────────────┬───────────┘
                           │              │
               ┌───────────▼──┐  ┌────────▼──────────┐
               │  Shorten API │  │  Redirect API      │
               │  (POST /urls)│  │  (GET /{code})     │
               └───────┬──────┘  └───────┬────────────┘
                       │                 │ cache-aside
                       │         ┌───────▼────────────┐
                       │         │   Redis Cluster     │
                       │         │   (10GB, LRU)       │
                       │         └───────┬────────────┘
                       │                 │ cache miss
                       │         ┌───────▼────────────┐
                       │         │  DB Read Replicas   │
                       │         │  (PostgreSQL)       │
                       │         └────────────────────┘
                       │
            ┌──────────▼──────────┐
            │  ID Generator       │
            │  (Snowflake / Seq)  │
            └──────────┬──────────┘
                       │
            ┌──────────▼──────────┐
            │  PostgreSQL Primary │
            │  (writes only)      │
            └──────────┬──────────┘
                       │
            ┌──────────▼──────────┐
            │   Kafka             │
            │  (click events)     │
            └──────────┬──────────┘
                       │
            ┌──────────▼──────────┐
            │  Analytics Workers  │
            │  (Flink)            │
            └──────────┬──────────┘
                       │
            ┌──────────▼──────────┐
            │   ClickHouse        │
            │  (analytics DB)     │
            └────────────────────┘
```

---

## Interview Talking Points

When walking through this in an interview:

1. **Start with requirements** — functional + non-functional
2. **Do the math** — 1,160 writes/s, 115,700 reads/s
3. **API design first** — `POST /urls`, `GET /{code}`
4. **Database choice** — PostgreSQL for URLs, Redis for cache, ClickHouse for analytics
5. **Short code generation** — Base62 of auto-increment ID, why not MD5
6. **Scaling read path** — Cache hit rate 99%+, load balancer, read replicas
7. **Analytics** — async via Kafka, don't slow redirects
8. **Deep dives** — expiration, rate limiting, custom aliases

---

## The Complete Bootcamp Recap

| Phase | Days | What You Learned |
|-------|------|-----------------|
| Phase 1: OOP Fundamentals | Days 1-10 | Classes, inheritance, polymorphism, abstract classes, magic methods, properties |
| Phase 2: Advanced Python | Days 11-17 | Composition vs inheritance, SOLID, 6 design patterns, data structures, trees & graphs |
| Phase 3: LLD | Days 18-25 | 5-step framework, Parking Lot, Library, Hotel, ATM, Chess, Elevator |
| Phase 4: HLD | Days 26-30 | Scalability, databases, caching, message queues, APIs, URL Shortener end-to-end |

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase4_HLD_Intro/Day30_URL_Shortener
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## What's Next?

You now have the foundation. Keep going:

0. **Continue to Phase 5 and 6 in this repository:**
   - **Phase 5: Advanced LLD** (Days 31–35): concurrency, LRU cache & rate limiter, movie ticket booking, notification system, ride sharing. Start at `Phase5_Advanced_LLD/Day31_Concurrency/README.md`
   - **Phase 6: HLD Deep Dives** (Days 36–40): consistent hashing & replication, distributed transactions, news feed, chat, and a payment-system capstone

1. **Practice LLD:** Design more systems (food delivery, inventory management, online auction)

2. **Practice HLD:** Design at scale: Netflix, Google Drive, YouTube

3. **Study resources:**
   - "Designing Data-Intensive Applications" by Martin Kleppmann
   - System Design Primer (GitHub)
   - ByteByteGo (YouTube)
   - Grokking System Design (educative.io)

4. **Mock interviews:**
   - Practice saying your design out loud
   - Time yourself — 45 minutes for a complete HLD
   - Pramp.com, Interviewing.io

**You've built a real foundation. Now practice, practice, practice.**

Consistency over speed — which is exactly what you started with. 🎓
