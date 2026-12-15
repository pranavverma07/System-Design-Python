# Day 21: Hotel Booking System — LLD

## Problem Statement

Design a Hotel Booking System that supports:
- Multiple room types (Single, Double, Suite) with different rates
- Booking rooms for a date range (check-in to check-out)
- Check-in and check-out operations
- Room service orders billed to the booking
- Final bill generation

---

## Step 1 — Requirements Breakdown

**Functional Requirements:**
- Search available rooms by type and date range
- Book a room (reservation)
- Check in → room becomes occupied
- Check out → calculate and generate bill (room charges + services)
- Order room service and add to booking bill
- Cancel a booking (within cancellation policy)

**Constraints:**
- A room cannot be double-booked for overlapping dates
- Bill = (nights × nightly rate) + room service charges
- Cancellation fee if cancelled within 24 hours

---

## Step 2 — Entities → Classes

| Noun | Class or Attribute? |
|------|-------------------|
| Hotel | ✓ Class (Singleton) |
| Room | ✓ Class |
| RoomType | Enum (SINGLE, DOUBLE, SUITE) |
| RoomStatus | Enum (AVAILABLE, OCCUPIED, MAINTENANCE) |
| Guest | ✓ Class |
| Booking | ✓ Class |
| BookingStatus | Enum (CONFIRMED, CHECKED_IN, CHECKED_OUT, CANCELLED) |
| RoomServiceOrder | ✓ Class |
| ServiceItem | ✓ Class / dataclass |
| Bill | ✓ Class |

---

## Step 3 — Relationships

```
Hotel
  ├── rooms: list[Room]
  └── bookings: dict[booking_id → Booking]

Room
  └── bookings: list[Booking] (to check availability)

Booking
  ├── references → Guest
  ├── references → Room
  ├── check_in_date, check_out_date
  └── service_orders: list[RoomServiceOrder]

RoomServiceOrder
  └── items: list[ServiceItem]

Bill
  ├── references → Booking
  ├── room_charge: float
  └── service_charge: float
```

---

## Step 4 — Core Methods

```
Hotel:
  search_rooms(room_type, check_in, check_out) → list[Room]
  book(guest, room, check_in, check_out)        → Booking
  check_in(booking_id)                          → None
  check_out(booking_id)                         → Bill
  cancel(booking_id)                            → float (cancellation fee)
  order_service(booking_id, items)              → RoomServiceOrder

Room:
  is_available(check_in, check_out)             → bool
  add_booking(booking)                          → None

Booking:
  nights()                                      → int
  room_charge()                                 → float
  service_charge()                              → float
  total_charge()                                → float
```

---

## Step 5 — Design Patterns Used

| Pattern | Where | Why |
|---------|-------|-----|
| **Singleton** | Hotel | Single hotel instance |
| **Strategy** | CancellationPolicy | Swap cancellation fee rules |
| **Builder** | BillBuilder | Compose bill from multiple charge sources |
| **Observer** | HotelObserver | Notify on booking events |

---

## Complete Implementation

See `solution.py` for the full runnable code.

### Key Enums

```python
class RoomType(Enum):
    SINGLE = "single"
    DOUBLE = "double"
    SUITE  = "suite"

class RoomStatus(Enum):
    AVAILABLE    = auto()
    OCCUPIED     = auto()
    MAINTENANCE  = auto()

class BookingStatus(Enum):
    CONFIRMED   = auto()
    CHECKED_IN  = auto()
    CHECKED_OUT = auto()
    CANCELLED   = auto()
```

### Availability Check (Key Logic)

```python
def is_available(self, check_in: date, check_out: date) -> bool:
    if self._status == RoomStatus.MAINTENANCE:
        return False
    for booking in self._bookings:
        if booking.status in (BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN):
            # Overlap: new_in < existing_out AND new_out > existing_in
            if check_in < booking.check_out and check_out > booking.check_in:
                return False
    return True
```

### Bill Generation

```python
class Bill:
    def __init__(self, booking: Booking):
        self._booking = booking
    
    @property
    def room_charge(self) -> float:
        return booking.nights() * booking.room.nightly_rate
    
    @property
    def service_charge(self) -> float:
        return sum(order.total() for order in booking.service_orders)
    
    @property
    def total(self) -> float:
        return self.room_charge + self.service_charge
```

---

## Test Scenarios

| Scenario | Expected Result |
|----------|----------------|
| Book available room | Booking created with CONFIRMED status |
| Double-book same room | RuntimeError: Room not available |
| Check in | Status → CHECKED_IN |
| Order room service | Added to booking |
| Check out | Bill generated = nights × rate + services |
| Cancel before deadline | Full refund or partial fee |
| Search by type + dates | Only available rooms returned |

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase3_LLD/Day21_Hotel_Booking
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up

**Day 22: ATM System** — Card authentication, PIN validation, balance inquiry, withdrawal with daily limits, and transaction history.
