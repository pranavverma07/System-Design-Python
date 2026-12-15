# Day 26: Scalability Basics

## Learning Objectives

By end of today you will:
- Understand what "scalability" means and why it matters
- Know the difference between vertical and horizontal scaling
- Understand load balancing concepts
- Know the CAP theorem and why it matters
- Recognize the key building blocks of distributed systems

---

## What is Scalability?

**Scalability** = the ability of a system to handle a growing amount of work by adding resources.

A system that works perfectly for 100 users should still work when you have 10 million users. If it breaks under load, it doesn't scale.

---

## Two Ways to Scale

### Vertical Scaling (Scale Up)

Make one machine bigger — more CPU, more RAM, faster disk.

```
Before:                   After:
[Server 4GB RAM]    →    [Server 64GB RAM]
[4 CPU cores]            [32 CPU cores]
```

**Pros:**
- Simple — no code changes needed
- No distribution complexity

**Cons:**
- Hardware limits — there's a maximum size
- Expensive — large machines cost much more per core
- Single point of failure — if this machine dies, everything dies

**When to use:** Early stage, when your app is simple and load is predictable.

---

### Horizontal Scaling (Scale Out)

Add more machines and distribute the load.

```
Before:                    After:
[Server A]           [Server A]
                     [Server B]
                     [Server C]
```

**Pros:**
- No upper limit — keep adding machines
- Fault tolerant — if one machine dies, others continue
- Cost effective — commodity hardware

**Cons:**
- Complexity — you need load balancers, coordination, distributed state
- Code may need to be stateless

**When to use:** When vertical scaling hits limits or for high availability.

---

## Load Balancer

A **Load Balancer** sits in front of your servers and distributes incoming requests across them.

```
                    ┌─ Server A ─┐
Client → LB ───────┤             │
                    └─ Server B ─┘
                    └─ Server C ─┘
```

### Load Balancing Algorithms

| Algorithm | How it works | Best for |
|-----------|-------------|---------|
| **Round Robin** | Request 1 → A, Request 2 → B, Request 3 → C, repeat | Equal load servers |
| **Least Connections** | Send to whichever server has fewest active connections | Long-running requests |
| **IP Hash** | Hash client IP → always same server | Session stickiness |
| **Weighted Round Robin** | Servers get requests proportional to their capacity | Mixed-size servers |

### Health Checks

Load balancers regularly ping each server. If a server doesn't respond, it's removed from the pool until it recovers.

---

## Stateless vs Stateful Servers

### Stateful (problematic for scaling)

```
User's session data stored on Server A.
If request goes to Server B → user is "logged out".
```

### Stateless (required for horizontal scaling)

```
Session data stored in Redis (shared cache).
Any server can handle any request.
```

**Rule:** For horizontal scaling, servers must be stateless. All state lives in a shared store (database, cache).

---

## CAP Theorem

Any distributed system can only guarantee **2 of these 3** properties:

| Property | Meaning |
|----------|---------|
| **C**onsistency | Every read gets the most recent write |
| **A**vailability | Every request gets a response (not necessarily latest data) |
| **P**artition Tolerance | System works even if network between nodes fails |

**In practice:** Network failures (partitions) happen. So you must choose between **CP** or **AP**:

- **CP systems** (prioritize consistency): During a partition, refuse requests rather than return stale data. Examples: HBase, Zookeeper
- **AP systems** (prioritize availability): During a partition, return the best available data (possibly stale). Examples: DynamoDB, Cassandra, CouchDB

**Most web apps choose AP** — it's better to show slightly old data than to show an error.

---

## Key Building Blocks

These are the components you'll combine to build any large system:

### 1. DNS
Translates domain names to IP addresses. The first step when a user visits your site.

### 2. Load Balancer
Distributes traffic across multiple servers.

### 3. Web/Application Servers
Run your application code. Should be stateless.

### 4. Database
Persistent storage. Can be SQL (relational) or NoSQL.

### 5. Cache
Fast in-memory storage (Redis, Memcached). Reduces database load.

### 6. CDN (Content Delivery Network)
Serves static files (images, CSS, JS) from servers closest to the user.

### 7. Message Queue
Decouples services. Producer sends messages; consumers process them asynchronously.

### 8. Object Storage
Stores files, images, videos (e.g., Amazon S3).

---

## A Typical Web Architecture

```
User
  │
  ▼
DNS (api.example.com → IP)
  │
  ▼
CDN (static assets: images, JS, CSS)
  │
  ▼
Load Balancer
  │        │
  ▼        ▼
Web A    Web B    (stateless application servers)
  │
  ├──────────────────┐
  ▼                  ▼
Database           Cache (Redis)
(PostgreSQL)       (hot data)
  │
  ▼
Object Storage (S3)
(user uploads, media)
  │
  ▼
Message Queue (RabbitMQ / Kafka)
  │
  ▼
Background Workers
(emails, reports, processing)
```

---

## Latency Numbers Every Engineer Should Know

| Operation | Time |
|-----------|------|
| L1 cache access | 1 ns |
| RAM access | 100 ns |
| SSD read | 100 μs |
| Network round-trip (same DC) | 500 μs |
| HDD read | 10 ms |
| Network round-trip (cross-country) | 150 ms |
| Database query (no cache) | 1-10 ms |
| Redis get | 0.1-1 ms |

**Takeaway:** Memory is 100,000× faster than disk. Caching is critical.

---

## Replication

**Database Replication** = keeping copies of your data on multiple machines.

```
Primary (writes)
    │
    ├──► Replica 1 (reads)
    ├──► Replica 2 (reads)
    └──► Replica 3 (reads)
```

**Benefits:**
- Read scaling: distribute read queries across replicas
- Fault tolerance: if primary fails, promote a replica
- Geographic: keep replicas near users

---

## Sharding (Horizontal Partitioning)

Split a large database into smaller pieces (shards), each on a different machine.

```
User IDs 1-1M    → Shard A (DB server 1)
User IDs 1M-2M   → Shard B (DB server 2)
User IDs 2M-3M   → Shard C (DB server 3)
```

**Common sharding keys:**
- User ID (most common)
- Geographic region
- Date range

**Problem:** Cross-shard queries are expensive. Choose your shard key carefully.

---

## Key Metrics

When designing a system, always calculate:

| Metric | What it means |
|--------|--------------|
| **QPS** (Queries Per Second) | Requests the system must handle |
| **DAU** (Daily Active Users) | How many users per day |
| **Storage** | How much data you need to store |
| **Bandwidth** | Data transferred in/out |

**Example estimate:**
- 1M DAU, each makes 10 requests/day
- QPS = 1M × 10 / 86,400 seconds ≈ **116 QPS** peak
- With 3× peak factor → need to handle **~350 QPS**

---

## Summary

| Concept | Key Point |
|---------|-----------|
| Vertical scaling | Simple, limited, single point of failure |
| Horizontal scaling | Complex, unlimited, fault tolerant |
| Load balancer | Distributes traffic, health checks |
| Stateless servers | Required for horizontal scaling |
| CAP theorem | Pick 2 of 3: Consistency, Availability, Partition tolerance |
| Replication | Copies for reads + fault tolerance |
| Sharding | Split data across machines for write scaling |

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase4_HLD_Intro/Day26_Scalability_Basics
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up

**Day 27: Databases — SQL vs NoSQL** — When to use relational vs document vs key-value vs column stores, indexing, ACID vs BASE, and how to choose the right database for your system.
