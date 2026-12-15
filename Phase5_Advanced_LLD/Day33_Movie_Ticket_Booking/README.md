# Day 33: Movie Ticket Booking System — LLD

## Problem Statement

Design the backend of a movie ticket booking platform (think BookMyShow / Fandango):

- Cities have cinemas, cinemas have screens, screens run **shows** of movies
- Users browse shows and see a **seat map** with live availability
- A user selects seats; they are **held** for a few minutes while the user pays
- If payment succeeds, the booking is **confirmed**; if it fails or the hold **expires**, seats are released
- **Two users must never book the same seat** — even when they click at the same moment
- Seats have types (regular, premium, recliner) with different prices

This is the #1 "LLD with concurrency" interview question. Everything from Day 31 is about to be used.

---

## Step 1 — Requirements

**Functional**
1. Search shows by movie / city / date
2. View seat map for a show (available / held / booked)
3. Hold N seats for a user (all-or-nothing) for `HOLD_SECONDS`
4. Confirm a booking with payment
5. Cancel a booking (refund per policy), releasing seats
6. Holds expire automatically

**Non-functional**
- No double booking (correctness > availability for the seat itself)
- Holds must not leak (expired holds must be reusable)
- Pricing rules change often (weekend, premium, offers)

**Out of scope today:** search ranking, recommendations, notifications (Day 34), payments internals (Day 40).

---

## Step 2 — Entities

| Noun | Class / Enum | Notes |
|------|--------------|-------|
| Movie | `Movie` (frozen dataclass) | title, duration, language |
| Cinema / Screen | `Cinema`, `Screen` | a screen has a seat **layout** |
| Seat | `Seat` (frozen dataclass) | row, number, `SeatType` — physical, never changes |
| Show | `Show` | movie + screen + start time; owns per-show seat **state** |
| Seat state | `SeatStatus` Enum | AVAILABLE, HELD, BOOKED |
| Hold | `SeatHold` | user, seats, expires_at |
| Booking | `Booking` | id, user, show, seats, amount, `BookingStatus` |
| Pricing | `PricingStrategy` | Strategy |
| Payment | `PaymentGateway` | interface (injected) |

**The key modelling insight:** a `Seat` is physical and shared by every show on that screen; its *availability* belongs to a **Show**. Same "type vs instance" idea as Book vs BookCopy (Day 20).

---

## Step 3 — Relationships

```
Cinema 1──* Screen 1──* Seat            (physical layout)
Movie  1──* Show  *──1 Screen
Show   1──* ShowSeat(state)             (availability per show)
User   1──* Booking *──1 Show
SeatLockManager ── holds per show       (concurrency lives here)
BookingService  ── uses SeatLockManager, PricingStrategy, PaymentGateway
```

---

## Step 4 — The Hard Part: Holding Seats Safely

```
User A: hold(A7, A8)   ┐
User B: hold(A8, A9)   ┘  same millisecond
```

Exactly one of them may get A8. Requirements for `hold()`:

1. **Atomic** — check all seats AND mark them held in one critical section
2. **All-or-nothing** — if A8 is taken, A wins nothing partial
3. **Expiring** — holds carry `expires_at`; an expired hold counts as free

```python
class SeatLockManager:
    def __init__(self, clock, hold_seconds=300):
        self._clock = clock
        self._hold_seconds = hold_seconds
        self._holds = {}                 # (show_id, seat_id) -> SeatHold
        self._lock = threading.Lock()

    def _is_free(self, show_id, seat_id):
        hold = self._holds.get((show_id, seat_id))
        return hold is None or hold.expires_at <= self._clock()

    def hold(self, show_id, seat_ids, user):
        with self._lock:                                         # 1. atomic
            taken = [s for s in seat_ids if not self._is_free(show_id, s)]
            if taken:
                raise SeatUnavailable(taken)                     # 2. all-or-nothing
            hold = SeatHold(user, tuple(seat_ids), self._clock() + self._hold_seconds)
            for s in seat_ids:
                self._holds[(show_id, s)] = hold                 # 3. expiring
            return hold
```

### In production: let the database be the referee

With many app servers, an in-process lock is not enough. Options:

| Approach | How | Trade-off |
|----------|-----|-----------|
| **Unique constraint** | `INSERT INTO seat_holds(show_id, seat_id, ...)` with a unique key; the 2nd insert fails | Simple, robust; need cleanup of expired rows |
| **Optimistic** | `UPDATE show_seats SET status='HELD', version=version+1 WHERE ... AND status='AVAILABLE' AND version=?` | No blocking; check affected-row count |
| **Pessimistic** | `SELECT ... FOR UPDATE` on the seat rows, then update | Correct, but holds DB locks during the transaction |
| **Redis** | `SET seat:{show}:{seat} user NX EX 300` per seat (Lua script for all-or-nothing) | Fast, TTL built in; Redis becomes critical |

Interview gold: say **"the seat hold is the consistency boundary — I'll make that one operation strongly consistent and keep everything else (search, browsing) eventually consistent and cached."**

---

## Step 5 — Booking Flow (State Machine)

```
           hold()                 confirm(payment ok)
AVAILABLE ────────► HELD ──────────────────────────► BOOKED
    ▲                │ expire / payment failed           │ cancel()
    └────────────────┴───────────────────────────────────┘
```

`BookingStatus`: `PENDING_PAYMENT → CONFIRMED → CANCELLED` (or `PENDING_PAYMENT → FAILED`).

```python
def confirm(self, hold, show, payment_method):
    if not self.locks.is_held_by(show.show_id, hold.seat_ids, hold.user):
        raise HoldExpired()                      # re-check! time may have passed
    amount = self.pricing.price(show, hold.seat_ids)
    if not self.gateway.charge(hold.user, amount, payment_method):
        self.locks.release(show.show_id, hold.seat_ids, hold.user)
        raise PaymentFailed()
    self.locks.mark_booked(show.show_id, hold.seat_ids, hold.user)
    return Booking(...)
```

**Subtle bug to mention:** the user's payment might succeed *after* the hold expired. Solutions: re-check the hold before charging (above), make the hold slightly longer than the payment timeout, and refund automatically if confirmation finds the seats gone.

---

## Step 6 — Pricing (Strategy + rules)

```python
class PricingStrategy(ABC):
    @abstractmethod
    def price(self, show, seats) -> int: ...

class SeatTypePricing(PricingStrategy):
    BASE = {SeatType.REGULAR: 200, SeatType.PREMIUM: 350, SeatType.RECLINER: 500}
    def price(self, show, seats):
        return sum(self.BASE[s.seat_type] for s in seats)

class WeekendSurcharge(PricingStrategy):         # Decorator over another strategy
    def __init__(self, inner, pct): self.inner, self.pct = inner, pct
    def price(self, show, seats):
        base = self.inner.price(show, seats)
        return round(base * (1 + self.pct)) if show.start.weekday() >= 5 else base
```

---

## Patterns Used

| Pattern | Where | Why |
|---------|-------|-----|
| Strategy | Pricing, refund policy | Business rules change constantly |
| Decorator | Surcharges / offers over a base price | Stackable rules |
| State | Booking & seat status | Legal transitions only |
| Facade | `BookingService` | One entry point for the API layer |
| Dependency injection | Clock, payment gateway | Testable time and payments |
| Observer (Day 34) | "Booking confirmed" → email/SMS | Decouple notifications |

---

## HLD Sketch

```
Client ─► API Gateway ─► Booking Service ─┬─► Postgres (shows, seats, bookings: strong consistency)
                                          ├─► Redis (seat holds with TTL, seat-map cache)
                                          ├─► Payment Service
                                          └─► Kafka "booking_confirmed" ─► Notifications, Analytics
Search / Catalog Service ─► Elasticsearch + CDN-cached posters (eventually consistent)
```

Hot shows (a blockbuster opening at midnight) concentrate millions of requests on a few thousand seats — mention a **virtual waiting room / queue** in front of the booking service.

---

## Key Takeaways

- Separate **physical seats** from **per-show seat state**
- The **hold** is the consistency boundary: atomic, all-or-nothing, expiring
- Re-check the hold at confirmation time; time passes during payment
- Pricing and refunds are Strategies; statuses are state machines
- Across servers, let the **database or Redis** be the referee

---

## Exercises

```bash
cd Phase5_Advanced_LLD/Day33_Movie_Ticket_Booking
python practice.py
```

1. **Shows & seat maps** — physical seats vs per-show state
2. **SeatLockManager** — atomic, all-or-nothing, expiring holds (tested with real threads)
3. **BookingService** — hold → pay → confirm/cancel with pricing strategies

Full reference design: `solution.py` (read it after the exercises).

---

## Next Up
**Day 34: Notification System** — multiple channels, user preferences, templates, retries with exponential backoff and dead letters.
