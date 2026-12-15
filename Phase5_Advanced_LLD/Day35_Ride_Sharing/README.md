# Day 35: Ride Sharing (Uber / Lyft) — LLD

## Problem Statement

Design the core of a ride-hailing app:

- Riders request a ride from A to B and get a fare **estimate**
- The system **matches** a nearby available driver
- The driver accepts (or declines → try the next driver)
- The trip moves through a **lifecycle**: requested → driver assigned → driver arrived → in progress → completed (or cancelled)
- Fares depend on vehicle type, distance, time, and **surge** (demand / supply)
- Both parties rate each other after the trip

---

## Step 1 — Requirements

**Functional**
1. Driver goes online/offline and streams location
2. Rider requests a ride (pickup, drop-off, vehicle type)
3. Match the best driver; handle declines and timeouts
4. Track trip status; allow cancellation with rules (fee after driver arrives)
5. Compute fare: base + per-km + per-minute, × surge multiplier
6. Ratings

**Non-functional**
- Matching in < 1–2 s
- Location updates are huge write traffic (every driver, every 4 s)
- A driver must never be assigned to two trips (consistency on assignment)

---

## Step 2 — Entities

| Concept | Class | Notes |
|---------|-------|-------|
| Location | `Location(lat, lng)` frozen | `distance_to()` |
| Rider, Driver | `Rider`, `Driver` | driver has `vehicle`, `status`, `location`, `rating` |
| Driver status | `DriverStatus` Enum | OFFLINE, AVAILABLE, ON_TRIP |
| Vehicle type | `VehicleType` Enum | ECONOMY, PREMIUM, XL |
| Trip | `Trip` | **state machine** |
| Trip status | `TripStatus` Enum | REQUESTED, ASSIGNED, ARRIVED, IN_PROGRESS, COMPLETED, CANCELLED |
| Matching | `MatchingStrategy` | nearest, best-rated, ETA-based |
| Pricing | `FareCalculator` + `SurgePolicy` | Strategy |
| Location index | `DriverIndex` | grid / geohash cells |
| Facade | `RideService` | request, accept, start, end, cancel |

---

## Step 3 — The Trip State Machine

```
REQUESTED ──assign──► ASSIGNED ──arrive──► ARRIVED ──start──► IN_PROGRESS ──end──► COMPLETED
    │                    │                    │
    └───── cancel ───────┴───── cancel ───────┘   (fee if cancelled after ARRIVED)
```

Encode legal transitions as **data**, not scattered `if`s:

```python
class Trip:
    TRANSITIONS = {
        TripStatus.REQUESTED:   {TripStatus.ASSIGNED, TripStatus.CANCELLED},
        TripStatus.ASSIGNED:    {TripStatus.ARRIVED, TripStatus.CANCELLED, TripStatus.REQUESTED},  # driver dropped
        TripStatus.ARRIVED:     {TripStatus.IN_PROGRESS, TripStatus.CANCELLED},
        TripStatus.IN_PROGRESS: {TripStatus.COMPLETED},
    }

    def _move(self, new):
        if new not in self.TRANSITIONS.get(self.status, set()):
            raise InvalidTransition(f"{self.status.name} -> {new.name}")
        self.history.append((self.status, new, self.clock()))
        self.status = new
```

The `history` list gives you an audit trail for free — great for support tickets and disputes.

---

## Step 4 — Matching (Strategy)

```python
class MatchingStrategy(ABC):
    @abstractmethod
    def rank(self, request, candidates) -> list[Driver]: ...

class NearestDriver(MatchingStrategy):
    def rank(self, request, candidates):
        return sorted(candidates, key=lambda d: d.location.distance_to(request.pickup))

class BestRatedNearby(MatchingStrategy):
    def __init__(self, radius_km): self.radius_km = radius_km
    def rank(self, request, candidates):
        near = [d for d in candidates if d.location.distance_to(request.pickup) <= self.radius_km]
        return sorted(near, key=lambda d: (-d.rating, d.location.distance_to(request.pickup)))
```

The service offers the trip to ranked drivers **one at a time**; a decline or timeout moves to the next. The offered driver is **reserved** (not offered to another rider) while deciding.

### Finding candidates fast: spatial index

Scanning every driver is O(N). Real systems bucket drivers into **grid cells / geohashes / H3 hexagons**:

```python
cell = (int(lat / CELL), int(lng / CELL))
candidates = drivers in cell and its 8 neighbours
```

Location updates just move a driver between cells — an O(1) dictionary operation.

---

## Step 5 — Pricing and Surge

```
fare = (base + per_km * km + per_min * minutes) * surge,   at least minimum_fare
surge = clamp(open_requests / available_drivers, 1.0, cap), rounded to 0.1
```

Surge is computed **per area** and **locked into the quote** the rider accepted — the rider pays what they saw, even if surge changes during the trip.

---

## Step 6 — Concurrency: no double assignment

Two riders' matching runs may pick the same driver at the same instant. Assign with a compare-and-set:

```python
def try_assign(driver, trip):
    with driver.lock:                       # or: UPDATE drivers SET status='ON_TRIP'
        if driver.status is not DriverStatus.AVAILABLE:      #     WHERE id=? AND status='AVAILABLE'
            return False
        driver.status = DriverStatus.ON_TRIP
        return True
```

---

## HLD Sketch

```
Driver app ── location every 4s ──► Location Service ──► Redis GEO / in-memory geo-index (sharded by city)
Rider app ── request ──► Ride Service ──► Matching Service ──► offers via push / websocket
                              │
                              ├─► Pricing Service (surge per geo cell, from demand/supply stream)
                              ├─► Trip DB (Postgres, state machine + history)
                              └─► Kafka: trip events ─► payments, receipts, analytics, ETA models
```

- Location writes are **ephemeral**: keep latest only in memory/Redis; archive to cheap storage asynchronously.
- Shard by **city/region**: matching never crosses cities.

---

## Patterns Used

| Pattern | Where |
|---------|-------|
| State | Trip lifecycle |
| Strategy | Matching, fare, surge, cancellation fee |
| Observer | Trip events → notifications (Day 34), payments |
| Facade | `RideService` |
| Repository / Index | `DriverIndex` |
| Dependency injection | Clock, distance function |

---

## Key Takeaways

- A **table of legal transitions** beats `if` chains; add a history for auditing
- **Matching is a ranking strategy** + a sequential offer loop with reservation
- **Spatial indexing** (grid/geohash) turns "who's nearby" into dictionary lookups
- **Surge is locked into the quote** — prices must be predictable for the user
- Driver assignment is the **consistency boundary** (compare-and-set)

---

## Exercises

```bash
cd Phase5_Advanced_LLD/Day35_Ride_Sharing
python practice.py
```

1. **Trip state machine** — transitions as data, history, cancellation fees
2. **Matching** — grid index + pluggable ranking strategies + offer/decline loop
3. **Fares and surge** — pricing strategy, surge policy, quotes locked at request time

Full reference design: `solution.py`.

---

## Next Up
**Phase 6 — HLD Deep Dives. Day 36: Consistent Hashing & Replication.**
