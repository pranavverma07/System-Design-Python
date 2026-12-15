# Day 27: Databases — SQL vs NoSQL

## Learning Objectives

By end of today you will:
- Understand the difference between SQL and NoSQL databases
- Know the 4 types of NoSQL databases
- Understand ACID vs BASE properties
- Know how to choose the right database for a given system
- Understand indexing and why it matters

---

## SQL (Relational) Databases

**Examples:** PostgreSQL, MySQL, SQLite, Oracle

Data is stored in **tables** with **rows** and **columns**. Tables are related to each other using **foreign keys**.

```sql
-- Users table
CREATE TABLE users (
    id         SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    email      VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Orders table (references users)
CREATE TABLE orders (
    id         SERIAL PRIMARY KEY,
    user_id    INTEGER REFERENCES users(id),
    total      DECIMAL(10, 2),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Join query
SELECT u.name, o.total
FROM users u
JOIN orders o ON u.id = o.user_id
WHERE u.email = 'alice@example.com';
```

### ACID Properties

SQL databases guarantee **ACID** for transactions:

| Property | Meaning | Example |
|----------|---------|---------|
| **A**tomicity | All operations succeed or all fail (no partial) | Transfer money: debit + credit both happen or neither |
| **C**onsistency | Database stays in valid state | Foreign key constraints always satisfied |
| **I**solation | Concurrent transactions don't interfere | Two people booking last seat — only one wins |
| **D**urability | Committed data survives crashes | Written to disk, not just memory |

### When to Use SQL

✓ Data has clear relationships (users → orders → products)
✓ You need complex queries with JOINs
✓ You need strong consistency (financial transactions)
✓ Your schema is well-defined and stable

---

## NoSQL Databases

NoSQL = "Not Only SQL". These databases sacrifice some SQL features for flexibility, speed, or scale.

### Why NoSQL?

- Need to store documents with flexible/variable structure
- Need to scale horizontally to massive sizes
- Need extremely high write throughput
- Data is best represented as key-value, graphs, or time-series

---

## 4 Types of NoSQL

### Type 1: Key-Value Stores

Data = (key, value) pairs. Like a giant dictionary.

**Examples:** Redis, DynamoDB, Memcached

```python
# Redis example
client.set("user:1001", json.dumps({"name": "Alice", "age": 30}))
value = client.get("user:1001")   # instant O(1) lookup
```

**Use for:**
- Session storage
- Caching
- User preferences
- Rate limiting counters

---

### Type 2: Document Databases

Data stored as documents (usually JSON). Each document can have different fields.

**Examples:** MongoDB, CouchDB, Firestore

```json
// MongoDB document
{
  "_id": "user_1001",
  "name": "Alice",
  "email": "alice@example.com",
  "address": {
    "city": "Mumbai",
    "state": "Maharashtra"
  },
  "orders": [
    {"id": "o1", "total": 1200},
    {"id": "o2", "total": 850}
  ]
}
```

**Use for:**
- User profiles (flexible attributes per user)
- Product catalogs (different products have different fields)
- Content management
- When schema changes frequently

---

### Type 3: Column-Family (Wide Column) Stores

Data stored by columns, optimized for time-series and analytics.

**Examples:** Apache Cassandra, HBase, Google Bigtable

```
row_key    | column: ts_1000 | column: ts_1001 | column: ts_1002
-----------+-----------------+-----------------+----------------
sensor_001 | 23.5°C          | 23.6°C          | 23.4°C
sensor_002 | 45.1°C          | 45.3°C          | 45.0°C
```

**Use for:**
- IoT sensor data
- Analytics and metrics
- Activity feeds (Twitter timeline)
- Anything with massive write throughput

---

### Type 4: Graph Databases

Data stored as nodes (entities) and edges (relationships).

**Examples:** Neo4j, Amazon Neptune

```
(Alice) --[FRIENDS_WITH]--> (Bob)
(Bob)   --[FRIENDS_WITH]--> (Carol)
(Alice) --[BOUGHT]--> (ProductX)
```

**Use for:**
- Social networks
- Recommendation engines
- Fraud detection
- Knowledge graphs

---

## ACID vs BASE

NoSQL databases often use BASE instead of ACID:

| Property | ACID (SQL) | BASE (NoSQL) |
|----------|-----------|-------------|
| Focus | Consistency | Availability |
| State | Consistent always | Eventually consistent |
| Example | Bank transfer | Shopping cart |

**BASE** = **B**asically **A**vailable, **S**oft state, **E**ventually consistent

*"Eventually consistent"* means: after a write, all replicas will converge to the same value — but it may take a few seconds.

---

## Indexing

An **index** is a data structure (usually a B-Tree) that speeds up queries.

```sql
-- Without index: scan ALL users to find email
SELECT * FROM users WHERE email = 'alice@example.com';
-- Time: O(n)

-- With index on email:
CREATE INDEX idx_users_email ON users(email);
-- Time: O(log n)
```

### Index Trade-offs

| Benefit | Cost |
|---------|------|
| Faster reads | Slower writes (index must be updated) |
| Faster WHERE/ORDER BY | More disk space |

**Rule:** Index columns you frequently filter or sort by. Don't index every column.

### Types of Indexes

| Type | Use for |
|------|---------|
| B-Tree (default) | Equality and range queries |
| Hash | Exact equality only (faster) |
| Composite | Multiple columns together |
| Full-text | Searching text content |
| Partial | Only index rows matching a condition |

---

## Database Sharding

When one DB server can't handle your data volume:

```
Shard by user_id:
  user_id 1-1,000,000     → DB Server 1
  user_id 1,000,001-2M    → DB Server 2
  user_id 2,000,001-3M    → DB Server 3
```

**Consistent Hashing**: A smarter sharding technique that minimizes data movement when you add/remove shards.

---

## Database Replication

```
Primary DB (all writes)
    │
    ├──► Read Replica 1
    ├──► Read Replica 2
    └──► Read Replica 3

Application: writes → Primary
             reads  → any replica
```

**Replication lag**: Replicas may be a few milliseconds behind the primary. Fine for most reads, not fine for "read your own write" scenarios.

---

## How to Choose a Database

Use this decision tree:

```
Do you need complex JOINs and ACID transactions?
  YES → SQL (PostgreSQL recommended)
  NO  → Continue...

Is it user sessions or caching?
  YES → Redis (key-value)

Is it user profiles or product catalogs (flexible schema)?
  YES → MongoDB (document)

Is it time-series / IoT / high-write analytics?
  YES → Cassandra (wide column)

Is it social graph or recommendations?
  YES → Neo4j (graph)
```

---

## SQL vs NoSQL Comparison

| | SQL | NoSQL |
|--|-----|-------|
| Schema | Fixed | Flexible |
| Relationships | JOINs | Embedded/denormalized |
| Consistency | Strong (ACID) | Eventual (BASE) |
| Horizontal scale | Hard | Easy |
| Query flexibility | Very high (SQL) | Limited |
| Best for | Transactions, reports | Scale, flexibility |

---

## Real System Examples

| System | Database Choice | Why |
|--------|-----------------|-----|
| Banking app | PostgreSQL | ACID transactions critical |
| Instagram profile | PostgreSQL | Structured + complex queries |
| Instagram feed | Cassandra | Massive write throughput |
| Uber location | Redis | Real-time, fast writes/reads |
| LinkedIn graph | Neo4j | Relationship queries |
| Amazon product | MongoDB | Flexible product attributes |
| Netflix cache | Redis + Memcached | Speed |

---

## Key Takeaways

1. **SQL**: structured, relational, ACID, great for transactions
2. **NoSQL**: flexible, scalable, BASE, 4 types for different needs
3. **Index** the columns you query; don't over-index
4. **Replicate** for read scale + fault tolerance
5. **Shard** for write scale when one server isn't enough
6. **Choose based on access patterns**, not popularity

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase4_HLD_Intro/Day27_Databases
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up

**Day 28: Caching & Load Balancing** — Redis patterns (cache-aside, write-through), CDN, cache eviction strategies, and advanced load balancing.
