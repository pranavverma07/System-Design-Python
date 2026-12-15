# Day 37: Distributed Transactions — 2PC, Sagas, Outbox

## The Problem

A single database gives you ACID transactions. Microservices split the data:

```
PlaceOrder = Orders DB: create order
           + Payments service: charge card
           + Inventory DB: reserve stock
           + Shipping service: book courier
```

There is no `BEGIN ... COMMIT` that spans four services. If the courier booking fails, the card was already charged. What now?

---

## Option 1 — Two-Phase Commit (2PC)

A **coordinator** asks every participant to *prepare*, then tells all of them to *commit* or *abort*.

```
Phase 1 (prepare / vote):   coordinator ──"can you commit?"──► every participant
                            participant: lock resources, write to its log, vote YES/NO
Phase 2 (decision):         all YES → "commit" to everyone
                            any NO / timeout → "abort" to everyone
```

**Guarantees:** atomic across participants.

**Problems:**
- **Blocking**: a participant that voted YES holds its locks until it hears the decision. If the coordinator crashes in between, participants are stuck ("in doubt").
- Latency: two network round-trips while holding locks.
- Every participant must support prepare (XA). Most SaaS APIs (Stripe, Twilio) don't.

**Used for:** databases internally (Spanner and CockroachDB use 2PC on top of Paxos/Raft groups, which removes the single-coordinator weak point), XA transactions between a DB and a message broker.

---

## Option 2 — Sagas

Break the transaction into **local transactions**, each with a **compensating action** that semantically undoes it.

| Step | Action | Compensation |
|------|--------|--------------|
| 1 | create order (PENDING) | mark order CANCELLED |
| 2 | reserve stock | release stock |
| 3 | charge card | refund |
| 4 | book courier | cancel booking |
| 5 | mark order CONFIRMED | — |

If step 4 fails: run compensations **in reverse**: refund, then release stock, then cancel the order.

### Orchestration vs choreography

| | Orchestration | Choreography |
|-|---------------|--------------|
| How | A central saga orchestrator calls each service | Each service reacts to events and emits the next one |
| Pros | Flow visible in one place, easy to test and change | No central component, loose coupling |
| Cons | The orchestrator is a component to run and keep available | Flow is implicit and spread across services; cyclic dependencies |
| Use when | 4+ steps, complex branching | 2–3 simple steps |

### Saga rules of thumb
- Compensations must be **idempotent** and **retryable**: they *must* eventually succeed.
- Sagas give **ACD without I**: other transactions can see intermediate states (an order that is PENDING). Design for it: semantic locks (a status field), commutative updates, re-reading values.
- Put irreversible steps (send email, ship parcel) **last**. Steps after them must be retryable until they succeed (the "pivot" step).
- Persist saga state after each step so a crashed orchestrator can resume.

---

## Option 3 — The Transactional Outbox (making "update DB + publish event" atomic)

A very common bug:

```python
db.save(order)              # succeeds
broker.publish("OrderPlaced", order)   # crashes here → event lost forever
```

Reversing the order is no better (event published for an order that was never saved).

**Outbox pattern:** write the event into an `outbox` table **in the same local DB transaction** as the business change. A separate relay process reads the outbox and publishes, marking rows sent.

```
BEGIN
  INSERT INTO orders ...
  INSERT INTO outbox(id, topic, payload) ...
COMMIT
                 relay: SELECT * FROM outbox WHERE sent = false → publish → UPDATE sent = true
```

The relay may crash after publishing but before marking sent, so it publishes **at least once**. Consumers must therefore be **idempotent** (dedupe by event id: Day 29). Change Data Capture (Debezium reading the DB's log) is a popular relay implementation.

---

## Choosing

| Situation | Choose |
|-----------|--------|
| One database | A local ACID transaction. Don't distribute what you don't have to! |
| Several databases you control, need strict atomicity, low latency OK | 2PC / a distributed SQL database |
| Several services, long-running, third-party APIs | Saga + outbox + idempotent consumers |
| "Save and notify" | Outbox |

---

## Key Takeaways

- 2PC is atomic but **blocking**; it relies on a coordinator and participants that can prepare
- Sagas replace rollback with **compensation**, run in reverse order
- Compensations and consumers must be **idempotent**
- Outbox + relay + idempotent consumer = reliable, effectively-once event-driven systems

---

## Exercises

```bash
cd Phase6_HLD_Deep_Dives/Day37_Distributed_Transactions
python practice.py
```

1. **Two-phase commit** coordinator with votes, aborts and an in-doubt participant
2. **Saga orchestrator** with reverse compensations, retries and a persisted log
3. **Outbox + relay + idempotent consumer** surviving crashes at the worst moment

---

## Next Up
**Day 38: News Feed** — fan-out on write vs read, merging timelines with heaps, the celebrity problem.
