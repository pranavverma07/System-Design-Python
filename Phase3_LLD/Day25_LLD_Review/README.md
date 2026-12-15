# Day 25: LLD Review & Interview Prep

## What You've Built in Phase 3

| Day | System | Key Patterns |
|-----|--------|-------------|
| 18 | LLD Approach & Framework | 5-step method |
| 19 | Parking Lot | Singleton, Factory, Strategy, Builder |
| 20 | Library Management | Singleton, Strategy (fines), Observer |
| 21 | Hotel Booking | Singleton, Strategy (cancellation), Observer |
| 22 | ATM System | Singleton, State machine, Command |
| 23 | Chess Game | Template Method, Strategy (pieces), Command |
| 24 | Elevator System | Singleton, Strategy (scheduler), State, Observer |

---

## The 5-Step Framework — Recall It Cold

```
1. REQUIREMENTS
   - What are the functional requirements?
   - What are the constraints?
   - What are the edge cases?

2. ENTITIES → CLASSES
   - Nouns → classes (or attributes?)
   - Verbs → methods

3. RELATIONSHIPS
   - "is-a" → inheritance
   - "has-a" → composition
   - "uses" → dependency / association

4. METHODS
   - What does each class expose?
   - State transitions?
   - Who creates, who owns?

5. PATTERNS
   - Singleton for system controllers
   - Factory for object creation
   - Strategy for swappable algorithms
   - Observer for event notifications
   - State for state machines
   - Builder for complex object construction
```

---

## Pattern Cheat Sheet

### When to use each pattern

| Situation | Pattern |
|-----------|---------|
| "Only one instance should exist" | Singleton |
| "Create objects without knowing the exact class" | Factory |
| "Different behaviors that can be swapped at runtime" | Strategy |
| "Notify multiple components when something happens" | Observer |
| "Object changes behavior based on internal state" | State |
| "Build complex objects step by step" | Builder |
| "Wrap additional behavior around an object" | Decorator |
| "Simplify a complex subsystem" | Facade |
| "Make two incompatible interfaces work together" | Adapter |
| "Record and undo operations" | Command |

---

## Enums — Always Use Them

```python
from enum import Enum, auto

# For types/categories — use string values (readable in output)
class VehicleType(Enum):
    MOTORCYCLE = "motorcycle"
    CAR        = "car"
    TRUCK      = "truck"

# For status/state — use auto() (order doesn't matter)
class SpotStatus(Enum):
    AVAILABLE = auto()
    OCCUPIED  = auto()
    RESERVED  = auto()
```

---

## Common Interview Questions

### Q: How would you design a Parking Lot?

**Walk through in 30 minutes:**

1. **Requirements** (3 min): Multiple floors, spot types, ticket system, fee calculation

2. **Entities** (5 min):
   ```
   ParkingLot, Floor, ParkingSpot, Vehicle (→ Motorcycle, Car, Truck)
   Ticket, Payment
   Enums: VehicleType, SpotType, SpotStatus, TicketStatus
   ```

3. **Relationships** (3 min):
   ```
   ParkingLot has Floors
   Floor has ParkingSpots
   ParkingSpot holds Vehicle (when occupied)
   Ticket references Vehicle + ParkingSpot
   ```

4. **Key methods** (5 min):
   ```
   ParkingLot.park(vehicle) → Ticket
   ParkingLot.unpark(ticket) → Payment
   ParkingSpot.can_fit(vehicle) → bool
   ParkingSpot.assign(vehicle), release()
   ```

5. **Patterns** (2 min):
   ```
   Singleton: ParkingLot
   Factory: VehicleFactory
   Strategy: FeeStrategy (flat / tiered / peak)
   Builder: ParkingLotBuilder
   ```

6. **Code** (12 min): Write the core classes

---

## What Interviewers Actually Evaluate

| They're checking | What they want to see |
|------------------|-----------------------|
| Clarity of thought | Step-by-step approach, not jumping to code |
| OOP skills | Encapsulation, proper relationships |
| Extensibility | "If we added X, would we need to change many classes?" |
| Completeness | Edge cases, error states, enums for statuses |
| Communication | Explain your choices: "I used Strategy here because..." |

---

## Red Flags to Avoid

1. **God class** — One class with 30 methods
   - Fix: Split by Single Responsibility

2. **No enums** — `if status == "active":` everywhere
   - Fix: `class Status(Enum): ACTIVE = auto()`

3. **Public attributes** — `ticket.amount = 0`
   - Fix: `@property` with `_private` backing fields

4. **Inheritance everywhere** — Everything extends something
   - Fix: Use composition ("has-a") for most relationships

5. **No error handling** — Assumes happy path only
   - Fix: Raise meaningful errors for invalid states

6. **Missing edge cases** — Full parking lot, blocked card, expired ticket
   - Fix: Think "what can go wrong?" and handle it

---

## 30-Minute Interview Template

```
00:00 – 03:00  Clarify requirements (ask questions!)
03:00 – 08:00  List entities, draw rough diagram
08:00 – 12:00  Define relationships and core methods
12:00 – 14:00  Mention design patterns you'll use (and why)
14:00 – 28:00  Write code — core classes first, details later
28:00 – 30:00  Review edge cases, mention what you'd improve
```

---

## 10 LLD Problems You Should Know

| System | Key Challenge |
|--------|--------------|
| Parking Lot | Spot-type matching, availability |
| Library | Book copies vs book, overdue fines |
| Hotel Booking | Date overlap detection |
| ATM | State machine, PIN security |
| Chess | Piece movement polymorphism, check detection |
| Elevator | SCAN scheduling, state transitions |
| Snake & Ladder | Board traversal, special squares |
| Movie Ticket Booking | Seat locking, concurrent bookings |
| Food Delivery App | Order states, restaurant + driver |
| Ride Sharing | Driver matching, trip states |

---

## Self-Assessment Checklist

For each LLD system you design, verify:

- [ ] Used enums for all status/type values
- [ ] No public instance attributes (use `_private` + `@property`)
- [ ] Abstract base class for extensible hierarchies
- [ ] Singleton for system controller where appropriate
- [ ] Factory for object creation (not `if type == "car": Car()` in main)
- [ ] Strategy for algorithms that might change (pricing, scheduling)
- [ ] Observer for events (notifications, logging)
- [ ] Meaningful error messages (not bare `raise Exception`)
- [ ] Edge cases handled (full, empty, invalid inputs)
- [ ] Can explain WHY each design decision was made

---

## Practice Problem (Timed — 30 minutes)

**Design a Movie Ticket Booking System:**

Requirements:
- Theaters have screens, each screen has seats
- Movies play at specific times (shows)
- Users book seats for a specific show
- No two users can book the same seat
- Support different seat types (REGULAR, PREMIUM, VIP)
- Price = base_price × seat_multiplier

Start your timer and apply the 5-step framework. Compare your design to these key classes:

```
MovieBookingSystem (Singleton)
Theater → Screen → Seat (SeatType, SeatStatus)
Movie → Show (references Movie + Screen + datetime)
Booking (references User + Show + list[Seat])
User
Payment
Enums: SeatType, SeatStatus, BookingStatus, PaymentStatus
Patterns: Singleton, Factory (BookingFactory), Strategy (PricingStrategy)
```

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase3_LLD/Day25_LLD_Review
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Phase 3 Complete!

You have designed 6 real systems from scratch:
- Applied Singleton, Factory, Strategy, Observer, State, Builder, Command
- Written production-quality Python with proper encapsulation
- Handled edge cases, state machines, and complex relationships

**Next: Phase 4 — High Level Design (HLD)**

You will learn how to scale these systems to handle millions of users:
- Databases (SQL vs NoSQL)
- Caching (Redis)
- Load Balancing
- Message Queues
- End-to-end system design

**Day 26: Scalability Basics** — Horizontal vs vertical scaling, load balancers, CAP theorem, and the building blocks of distributed systems.
