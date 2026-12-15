# Day 40: Payment System (Capstone)

> This capstone uses almost everything from the course: value objects (Day 9), state machines (Day 10/35), Strategy/Adapter (Days 14–15), idempotency (Day 29), concurrency (Day 31), sagas and outbox (Day 37), plus a new one: **double-entry bookkeeping**.

## Problem Statement

Design the payment backend of an e-commerce marketplace (think Stripe / Adyen integration inside Amazon or Uber):

- Buyers pay for orders; money goes to the platform and then to sellers (minus fees)
- Card processing is done by external **Payment Service Providers (PSPs)**: Stripe, Adyen, Braintree
- Refunds, partial refunds, payouts
- **Never charge twice. Never lose money. Every cent is auditable.**

---

## Part 1 — Money is not a float

```python
>>> 0.1 + 0.2
0.30000000000000004
```

Store **integer minor units** (cents) plus a currency, or use `decimal.Decimal`. Never mix currencies without an explicit conversion. A `Money` value object (Day 9) enforces this.

---

## Part 2 — Double-entry ledger

Every movement of money is a **transaction** made of **entries** that sum to zero: money is never created or destroyed, only moved between **accounts**.

```
Buyer pays $100 for an order, platform fee 10%:

  account                     debit    credit
  buyer_card (external)               100.00
  platform_receivable        100.00
  ── later, on settlement ──
  platform_receivable                 100.00
  seller_payable_42           90.00
  platform_revenue            10.00
```

Rules:
- A transaction's entries **sum to zero**, or it is rejected
- The ledger is **append-only**: corrections are new reversing transactions, never edits
- Balances are **derived** by summing entries (cache them, but the entries are the truth)
- Every transaction has an **idempotency key / reference** (the payment id), so retries can't double-post

This is how banks have worked for 500 years, and it makes "where did the money go?" answerable.

---

## Part 3 — Payment lifecycle (state machine)

```
CREATED ──authorize──► AUTHORIZED ──capture──► CAPTURED ──refund──► (PARTIALLY_)REFUNDED
   │                       │
   └──► FAILED             └──void──► VOIDED
```

- **Authorize** reserves funds on the card; **capture** actually takes them (e.g. when the item ships)
- Each transition calls the PSP and, on success, posts ledger entries
- Unknown outcomes (timeouts!) are the hard part: **did the charge happen or not?**

### Handling PSP timeouts

1. Send the PSP **our** idempotency key (all major PSPs support it). Retrying with the same key can never double-charge.
2. Retry transient failures with backoff (Day 34).
3. If still unknown, mark the payment `PENDING_VERIFICATION` and let a background job **query the PSP** for the outcome.

---

## Part 4 — Idempotency at our API

Client → our API is also unreliable. `POST /payments` with header `Idempotency-Key: <uuid>`:

| Request seen before? | Response |
|----------------------|----------|
| No | process, store `(key → request hash, response)` |
| Yes, same body | return the stored response, do nothing |
| Yes, different body | `422` key reuse error |
| Yes, still processing | `409` try later (protects against concurrent duplicates) |

---

## Part 5 — Reconciliation

Our ledger, the PSP, and the bank can disagree (bugs, partial outages, chargebacks, fees). Every night:

```
our ledger records for date D   ⟷   PSP settlement report for date D
  matched                → ok
  in ours, not in PSP    → investigate (PSP failed after we recorded? capture lost?)
  in PSP, not in ours    → investigate (we crashed after the PSP charged!)
  amounts differ         → investigate (fees, currency, partial capture)
```

Reconciliation is the safety net that makes "eventually correct" acceptable for a money system.

---

## Architecture

```
Checkout ─► Payment API (idempotency) ─► Payment Service (state machine)
                                              │  ├─► PSP adapters: Stripe / Adyen (Adapter + Strategy for routing)
                                              │  └─► Ledger Service (double-entry, append-only, strongly consistent DB)
                                              └─► Outbox ─► Kafka "payment_events" ─► Orders, Notifications, Payouts
Nightly: Reconciliation job ◄── PSP settlement files
Wallet / Payouts ─► scheduled transfers to sellers' bank accounts
```

- The ledger lives in a **relational DB with ACID transactions** (this is where strong consistency matters most)
- PSP routing strategy: by region, card type, cost, or failover when a PSP is down
- PCI-DSS: never store raw card numbers; use PSP-hosted fields and **tokens**

---

## Key Takeaways

- **Integers + currency**, never floats
- **Double-entry, append-only ledger**: every transaction sums to zero; balances are derived
- **State machine** for payments; **idempotency keys** end to end (client → us → PSP)
- Timeouts mean **unknown**, not failed: verify before retrying differently
- **Reconciliation** catches what everything else missed

---

## Exercises

```bash
cd Phase6_HLD_Deep_Dives/Day40_Payment_System
python practice.py
```

1. **Double-entry ledger** with Money, balanced transactions and idempotent posting
2. **Payment processor**: state machine + idempotent API + flaky PSP with retries
3. **Reconciliation**: matching our records against the PSP's report

---

## 🎉 Course complete

You've gone from classes and objects to designing payment systems. Next steps:
- Re-do exercises without hints after a week: retrieval practice builds real skill
- Explain each design aloud in 10 minutes as if in an interview
- Read: *Designing Data-Intensive Applications* (Kleppmann), *System Design Interview* Vol 1 & 2 (Alex Xu)
- Build one of these systems for real with a database, a queue and a web API
