# Day 29: Message Queues & APIs

## Learning Objectives

By end of today you will:
- Understand why message queues exist and what problems they solve
- Know the difference between Kafka and RabbitMQ
- Understand common messaging patterns
- Know REST API design principles
- Understand the difference between REST and GraphQL
- Know what an API Gateway does

---

## The Problem Message Queues Solve

### Synchronous communication (tight coupling)

```
User places order
    ↓
Order Service calls → Inventory Service  (if this is slow, user waits)
                   → Payment Service     (if this fails, order fails)
                   → Email Service       (if this is down, whole order fails)
                   → Analytics Service
```

All of these must complete before the user gets a response. One slow service slows everything.

### Asynchronous communication (loose coupling)

```
User places order
    ↓
Order Service publishes "ORDER_PLACED" event to queue
    ↓
Returns success to user immediately (200 OK)

Meanwhile, in background:
Queue → Inventory Service (updates stock)
Queue → Payment Service   (charges card)
Queue → Email Service     (sends confirmation)
Queue → Analytics         (records event)
```

User gets instant response. Services process at their own pace.

---

## Message Queue Concepts

### Producer
The service that sends messages to the queue.

### Consumer
The service that reads and processes messages.

### Queue (Point-to-Point)
One producer, one consumer. Each message processed by exactly one consumer.

```
Producer → [Queue] → Consumer A
```

Use case: Task processing, job queues.

### Topic / Pub-Sub
One producer, multiple consumers. Each consumer gets a copy of every message.

```
Producer → [Topic] → Consumer A (gets copy)
                  → Consumer B (gets copy)
                  → Consumer C (gets copy)
```

Use case: Event broadcasting (order placed → email, inventory, analytics).

---

## RabbitMQ — Traditional Message Broker

RabbitMQ is a classic message broker. Messages are pushed to consumers.

**Best for:**
- Task queues (worker pool)
- RPC-style communication
- Messages you need to guarantee are processed exactly once
- Complex routing rules

### RabbitMQ Concepts

```
Producer → Exchange → (routing rules) → Queue → Consumer
```

| Exchange Type | How it routes |
|---------------|--------------|
| Direct | Route by exact routing key |
| Topic | Route by pattern ("order.created", "order.*") |
| Fanout | Broadcast to all queues |
| Headers | Route by message headers |

---

## Apache Kafka — Distributed Streaming Platform

Kafka is a distributed log. Messages are written to partitions and retained for a configured period (days/weeks).

**Best for:**
- High throughput (millions of messages/second)
- Event sourcing / audit logs
- Multiple independent consumers reading the same events
- Stream processing

### Key Kafka Concepts

```
Topic: "orders"
  Partition 0: [msg1] [msg2] [msg3]...
  Partition 1: [msg4] [msg5] [msg6]...
  Partition 2: [msg7] [msg8] [msg9]...

Consumer Group A (analytics): reads all partitions
Consumer Group B (email):     reads all partitions independently
```

**Consumer Groups:** Multiple services can all read from the same topic, each at their own pace, without interfering.

### RabbitMQ vs Kafka

| | RabbitMQ | Kafka |
|--|---------|-------|
| Message model | Push to consumer | Pull by consumer |
| Retention | Deleted after consumed | Retained for days/weeks |
| Throughput | Moderate (~50K/s) | Very high (1M+/s) |
| Use case | Task queues, routing | Event streaming, logs |
| Consumer groups | No (use topics) | Yes (independent reads) |
| Order guarantee | Per queue | Per partition |
| Replay | No | Yes (consumers can rewind) |

---

## Messaging Patterns

### Pattern 1: Task Queue (Work Queue)

Distribute tasks among workers. Each task processed by exactly one worker.

```
Task Producer → [Queue] → Worker 1  ← round-robin
                       → Worker 2
                       → Worker 3
```

Use: Image resizing, email sending, report generation.

### Pattern 2: Fan-Out

Broadcast one event to multiple independent services.

```
"ORDER_PLACED" event → Topic → Email Service
                            → Inventory Service
                            → Analytics Service
                            → Fraud Detection
```

### Pattern 3: Event Sourcing

Store all events, not just current state. Replay events to rebuild state.

```
Events:
  AccountCreated(id=1, owner=Alice)
  MoneyDeposited(id=1, amount=1000)
  MoneyWithdrawn(id=1, amount=200)

Current balance = replay all events = 800
```

### Pattern 4: Dead Letter Queue (DLQ)

When a message fails processing N times, move it to a DLQ for inspection.

```
Queue → Consumer (fails 3 times) → Dead Letter Queue → Alert team
```

---

## REST API Design

**REST** (Representational State Transfer) = architectural style for HTTP APIs.

### REST Principles

1. **Stateless** — each request has all info needed
2. **Resource-based** — URL = resource, method = action
3. **Uniform interface** — consistent patterns

### HTTP Methods

| Method | Action | Idempotent? | Example |
|--------|--------|------------|---------|
| GET | Read | Yes | `GET /users/1` |
| POST | Create | No | `POST /users` |
| PUT | Replace | Yes | `PUT /users/1` |
| PATCH | Partial update | No | `PATCH /users/1` |
| DELETE | Delete | Yes | `DELETE /users/1` |

### URL Naming Rules

```
✓ Good (nouns, plural, lowercase, hierarchical)
GET  /users              → list all users
GET  /users/1            → get user 1
POST /users              → create user
PUT  /users/1            → update user 1
DELETE /users/1          → delete user 1
GET  /users/1/orders     → get user 1's orders
POST /users/1/orders     → create order for user 1

✗ Bad (verbs in URL)
GET  /getUsers
POST /createUser
POST /users/1/updateName
```

### HTTP Status Codes

| Code | Meaning | When to use |
|------|---------|------------|
| 200 OK | Success | GET, PUT, PATCH returns |
| 201 Created | Resource created | POST returns |
| 204 No Content | Success, no body | DELETE returns |
| 400 Bad Request | Invalid input | Validation failure |
| 401 Unauthorized | Not authenticated | No token provided |
| 403 Forbidden | Not authorized | Token valid but no permission |
| 404 Not Found | Resource missing | User/Order doesn't exist |
| 409 Conflict | Duplicate resource | Username already taken |
| 429 Too Many Requests | Rate limited | Slow down |
| 500 Internal Server Error | Server bug | Handle gracefully |

### Pagination

Never return all records. Always paginate.

```
# Cursor-based (best for feeds)
GET /posts?cursor=eyJpZCI6MTAwfQ==&limit=20

# Offset-based (easy for fixed data)
GET /users?page=2&per_page=50

Response:
{
  "data": [...],
  "pagination": {
    "total": 10000,
    "page": 2,
    "per_page": 50,
    "next_cursor": "eyJpZCI6MTUwfQ=="
  }
}
```

---

## REST vs GraphQL

### GraphQL

Client specifies exactly what data it needs. No over-fetching or under-fetching.

```graphql
# GraphQL query — client chooses fields
query {
  user(id: "1") {
    name
    email
    orders(last: 5) {
      id
      total
      items {
        product { name }
        quantity
      }
    }
  }
}
```

One endpoint: `POST /graphql`

### REST vs GraphQL Comparison

| | REST | GraphQL |
|--|------|---------|
| Endpoints | Many (`/users`, `/orders`) | One (`/graphql`) |
| Response shape | Fixed | Client-defined |
| Over-fetching | Common | Eliminated |
| Under-fetching | Multiple requests needed | Single request |
| Caching | Easy (HTTP cache) | Complex |
| Learning curve | Low | Higher |
| Best for | Simple CRUD, microservices | Complex client needs, mobile |

---

## API Gateway

An **API Gateway** is the single entry point for all client requests to your microservices.

```
Client
  ↓
API Gateway
  ├── Authentication & Authorization
  ├── Rate Limiting
  ├── Request Routing
  ├── Load Balancing
  ├── SSL Termination
  ├── Request/Response Transformation
  └── Logging & Monitoring
  ↓         ↓         ↓
User     Order     Product
Service  Service   Service
```

### What API Gateway Does

| Function | Description |
|----------|-------------|
| **Auth** | Validate JWT tokens before forwarding |
| **Rate limiting** | 100 requests/minute per user |
| **Routing** | `/api/users/*` → User Service |
| **Aggregation** | Combine multiple service responses |
| **SSL** | Handle HTTPS, services talk plain HTTP internally |
| **Logging** | Log all requests centrally |

**Examples:** AWS API Gateway, Kong, Nginx, Traefik

---

## Rate Limiting

Protect APIs from abuse.

```python
# Token Bucket algorithm (most common)
# Each user gets N tokens per window
# Each request consumes 1 token
# Unused tokens don't accumulate beyond max

import redis
import time

def is_allowed(user_id: str, max_requests: int = 100, window: int = 60) -> bool:
    key   = f"rate:{user_id}:{int(time.time() // window)}"
    count = redis.incr(key)
    if count == 1:
        redis.expire(key, window)
    return count <= max_requests
```

### Rate Limit Response

```
HTTP 429 Too Many Requests
Retry-After: 30
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1717862400
```

---

## Webhooks

Instead of polling an API, the server calls you when something happens.

```
Without webhooks (polling):
  Your app → "Is payment done?" → API → No
  Your app → "Is payment done?" → API → No
  Your app → "Is payment done?" → API → Yes  (wasteful)

With webhooks:
  You register: "Call POST /my-app/webhook when payment done"
  Payment done → API calls POST /my-app/webhook with event data
  Your app handles it immediately
```

---

## Summary

| Concept | Key Point |
|---------|-----------|
| Message Queue | Decouple services, async processing |
| RabbitMQ | Push-based, routing rules, task queues |
| Kafka | Pull-based, high throughput, replay, event log |
| REST | Resource-based, standard HTTP methods |
| GraphQL | Client defines response shape, one endpoint |
| API Gateway | Single entry point, auth, rate limit, routing |
| Rate Limiting | Protect APIs — token bucket or sliding window |
| Webhooks | Server pushes events instead of client polling |

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase4_HLD_Intro/Day29_MessageQueues_APIs
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up

**Day 30: End-to-End URL Shortener Design** — Design a real system from scratch using everything you've learned: LLD, HLD, databases, caching, and APIs.
