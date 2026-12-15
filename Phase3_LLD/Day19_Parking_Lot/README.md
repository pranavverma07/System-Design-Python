# Day 19: Parking Lot System — LLD

## Problem Statement

Design a Parking Lot system that can:
- Accommodate multiple floors, each with multiple parking spots
- Handle different vehicle types (Motorcycle, Car, Truck)
- Assign the nearest available spot for a vehicle
- Issue tickets on entry, calculate fees on exit
- Track real-time availability

---

## Step 1 — Requirements Breakdown

**Functional Requirements:**
- Park a vehicle → get a ticket
- Unpark a vehicle → calculate and pay fee
- Different spot sizes for different vehicle types
- Multiple floors, multiple spots per floor
- Check available spots (by type)

**Non-Functional:**
- Consistent state (no double-booking)
- Easy to extend (new vehicle types, pricing strategies)

**Constraints:**
- A motorcycle fits in any spot
- A car fits in regular or large
- A truck fits only in large spots
- Fee = hours parked × hourly rate (per vehicle type)

---

## Step 2 — Entities → Classes

| Noun | Class or Attribute? |
|------|-------------------|
| Parking Lot | ✓ Class (Singleton) |
| Floor | ✓ Class |
| Parking Spot | ✓ Class |
| Vehicle | ✓ Class (abstract base) |
| Motorcycle / Car / Truck | ✓ Subclasses of Vehicle |
| Ticket | ✓ Class |
| Payment | ✓ Class |
| Spot type (compact/regular/large) | Enum |
| Spot status (available/occupied) | Enum |
| Vehicle type (motorcycle/car/truck) | Enum |
| License plate | Attribute of Vehicle |
| Entry/exit time | Attribute of Ticket |

---

## Step 3 — Relationships

```
ParkingLot
  └── has many → Floor
        └── has many → ParkingSpot
                         └── holds → Vehicle (when occupied)

Vehicle (abstract)
  ├── Motorcycle
  ├── Car
  └── Truck

Ticket
  ├── references → Vehicle
  ├── references → ParkingSpot
  └── holds → entry_time, exit_time

Payment
  └── references → Ticket
```

**Key Relationships:**
- ParkingLot **has** Floors (composition)
- Floor **has** ParkingSpots (composition)
- ParkingSpot **holds** a Vehicle (aggregation — spot exists without vehicle)
- Ticket **references** Vehicle and Spot (association)

---

## Step 4 — Core Methods

```
ParkingLot:
  park(vehicle)         → Ticket
  unpark(ticket)        → Payment
  available_spots(type) → int
  get_spot(vehicle)     → ParkingSpot | None

Floor:
  get_available_spot(vehicle_type) → ParkingSpot | None
  available_count(spot_type)       → int

ParkingSpot:
  assign(vehicle)  → None
  release()        → None
  can_fit(vehicle) → bool

Vehicle (abstract):
  vehicle_type     → VehicleType (property)
  license_plate    → str (property)

Ticket:
  checkout()       → timedelta (duration)
  is_active        → bool (property)

Payment:
  calculate_fee()  → float
```

---

## Step 5 — Design Patterns Used

| Pattern | Where | Why |
|---------|-------|-----|
| **Singleton** | ParkingLot | Only one parking lot instance |
| **Factory** | VehicleFactory | Create correct Vehicle subclass |
| **Strategy** | FeeStrategy | Swap pricing rules without changing Ticket |
| **State** | TicketStatus enum | Ticket is ACTIVE or PAID |

---

## Complete Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Optional


# ─── Enums ───────────────────────────────────────────────────────────────────

class VehicleType(Enum):
    MOTORCYCLE = "motorcycle"
    CAR        = "car"
    TRUCK      = "truck"


class SpotType(Enum):
    COMPACT = "compact"   # fits motorcycle only
    REGULAR = "regular"   # fits motorcycle, car
    LARGE   = "large"     # fits any vehicle


class SpotStatus(Enum):
    AVAILABLE = auto()
    OCCUPIED  = auto()


class TicketStatus(Enum):
    ACTIVE = auto()
    PAID   = auto()


# ─── Vehicle Hierarchy ───────────────────────────────────────────────────────

class Vehicle(ABC):
    def __init__(self, license_plate: str):
        self._license_plate = license_plate

    @property
    def license_plate(self) -> str:
        return self._license_plate

    @property
    @abstractmethod
    def vehicle_type(self) -> VehicleType:
        pass

    @property
    @abstractmethod
    def compatible_spots(self) -> list[SpotType]:
        """Spot types this vehicle can park in, ordered by preference (smallest first)."""
        pass

    def __repr__(self):
        return f"{self.__class__.__name__}({self._license_plate})"


class Motorcycle(Vehicle):
    @property
    def vehicle_type(self) -> VehicleType:
        return VehicleType.MOTORCYCLE

    @property
    def compatible_spots(self) -> list[SpotType]:
        return [SpotType.COMPACT, SpotType.REGULAR, SpotType.LARGE]


class Car(Vehicle):
    @property
    def vehicle_type(self) -> VehicleType:
        return VehicleType.CAR

    @property
    def compatible_spots(self) -> list[SpotType]:
        return [SpotType.REGULAR, SpotType.LARGE]


class Truck(Vehicle):
    @property
    def vehicle_type(self) -> VehicleType:
        return VehicleType.TRUCK

    @property
    def compatible_spots(self) -> list[SpotType]:
        return [SpotType.LARGE]


# ─── Factory ─────────────────────────────────────────────────────────────────

class VehicleFactory:
    _registry = {
        VehicleType.MOTORCYCLE: Motorcycle,
        VehicleType.CAR:        Car,
        VehicleType.TRUCK:      Truck,
    }

    @classmethod
    def create(cls, vehicle_type: VehicleType, license_plate: str) -> Vehicle:
        klass = cls._registry.get(vehicle_type)
        if not klass:
            raise ValueError(f"Unknown vehicle type: {vehicle_type}")
        return klass(license_plate)


# ─── Parking Spot ────────────────────────────────────────────────────────────

class ParkingSpot:
    def __init__(self, spot_id: str, spot_type: SpotType):
        self._spot_id  = spot_id
        self._spot_type = spot_type
        self._status   = SpotStatus.AVAILABLE
        self._vehicle: Optional[Vehicle] = None

    @property
    def spot_id(self) -> str:
        return self._spot_id

    @property
    def spot_type(self) -> SpotType:
        return self._spot_type

    @property
    def status(self) -> SpotStatus:
        return self._status

    @property
    def is_available(self) -> bool:
        return self._status == SpotStatus.AVAILABLE

    def can_fit(self, vehicle: Vehicle) -> bool:
        return self._spot_type in vehicle.compatible_spots

    def assign(self, vehicle: Vehicle) -> None:
        if not self.is_available:
            raise RuntimeError(f"Spot {self._spot_id} is already occupied")
        if not self.can_fit(vehicle):
            raise RuntimeError(f"{vehicle} cannot park in {self._spot_type.value} spot")
        self._vehicle = vehicle
        self._status  = SpotStatus.OCCUPIED

    def release(self) -> None:
        self._vehicle = None
        self._status  = SpotStatus.AVAILABLE

    def __repr__(self):
        status = "FREE" if self.is_available else f"TAKEN"
        return f"Spot({self._spot_id}, {self._spot_type.value}, {status})"


# ─── Ticket ──────────────────────────────────────────────────────────────────

class Ticket:
    _counter = 0

    def __init__(self, vehicle: Vehicle, spot: ParkingSpot):
        Ticket._counter += 1
        self._ticket_id  = f"T{Ticket._counter:04d}"
        self._vehicle    = vehicle
        self._spot       = spot
        self._entry_time = datetime.now()
        self._exit_time: Optional[datetime] = None
        self._status     = TicketStatus.ACTIVE

    @property
    def ticket_id(self) -> str:
        return self._ticket_id

    @property
    def vehicle(self) -> Vehicle:
        return self._vehicle

    @property
    def spot(self) -> ParkingSpot:
        return self._spot

    @property
    def entry_time(self) -> datetime:
        return self._entry_time

    @property
    def is_active(self) -> bool:
        return self._status == TicketStatus.ACTIVE

    def checkout(self) -> timedelta:
        if not self.is_active:
            raise RuntimeError("Ticket already checked out")
        self._exit_time = datetime.now()
        self._status    = TicketStatus.PAID
        return self._exit_time - self._entry_time

    def duration_hours(self) -> float:
        if self._exit_time is None:
            delta = datetime.now() - self._entry_time
        else:
            delta = self._exit_time - self._entry_time
        return max(delta.total_seconds() / 3600, 1/60)   # minimum 1 minute

    def __repr__(self):
        return (f"Ticket({self._ticket_id}, {self._vehicle.license_plate}, "
                f"Spot={self._spot.spot_id}, {self._status.name})")


# ─── Fee Strategy (Strategy Pattern) ─────────────────────────────────────────

class FeeStrategy(ABC):
    @abstractmethod
    def calculate(self, ticket: Ticket) -> float:
        pass


class FlatRateStrategy(FeeStrategy):
    """Fixed hourly rate regardless of vehicle type."""
    def __init__(self, rate_per_hour: float = 50.0):
        self._rate = rate_per_hour

    def calculate(self, ticket: Ticket) -> float:
        return round(ticket.duration_hours() * self._rate, 2)


class TieredRateStrategy(FeeStrategy):
    """Different rates per vehicle type."""
    RATES = {
        VehicleType.MOTORCYCLE: 20.0,
        VehicleType.CAR:        50.0,
        VehicleType.TRUCK:      100.0,
    }

    def calculate(self, ticket: Ticket) -> float:
        rate = self.RATES[ticket.vehicle.vehicle_type]
        return round(ticket.duration_hours() * rate, 2)


# ─── Payment ─────────────────────────────────────────────────────────────────

@dataclass
class Payment:
    ticket:  Ticket
    amount:  float
    paid_at: datetime = field(default_factory=datetime.now)

    def __repr__(self):
        return (f"Payment(ticket={self.ticket.ticket_id}, "
                f"₹{self.amount:.2f}, at={self.paid_at.strftime('%H:%M:%S')})")


# ─── Floor ───────────────────────────────────────────────────────────────────

class Floor:
    def __init__(self, floor_number: int, spots: list[ParkingSpot]):
        self._floor_number = floor_number
        self._spots        = spots

    @property
    def floor_number(self) -> int:
        return self._floor_number

    def get_available_spot(self, vehicle: Vehicle) -> Optional[ParkingSpot]:
        """Returns first available spot that fits the vehicle (prefers smallest fitting spot)."""
        for spot_type in vehicle.compatible_spots:
            for spot in self._spots:
                if spot.spot_type == spot_type and spot.is_available:
                    return spot
        return None

    def available_count(self, spot_type: Optional[SpotType] = None) -> int:
        if spot_type:
            return sum(1 for s in self._spots if s.spot_type == spot_type and s.is_available)
        return sum(1 for s in self._spots if s.is_available)

    def __repr__(self):
        available = self.available_count()
        total     = len(self._spots)
        return f"Floor({self._floor_number}, {available}/{total} available)"


# ─── Parking Lot (Singleton) ──────────────────────────────────────────────────

class ParkingLot:
    _instance: Optional[ParkingLot] = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, name: str, floors: list[Floor],
                 fee_strategy: Optional[FeeStrategy] = None):
        if hasattr(self, "_initialized"):
            return
        self._name         = name
        self._floors       = floors
        self._fee_strategy = fee_strategy or TieredRateStrategy()
        self._active_tickets: dict[str, Ticket] = {}   # license_plate → Ticket
        self._initialized  = True

    @classmethod
    def reset(cls):
        """For testing — clears the singleton."""
        cls._instance = None

    @property
    def name(self) -> str:
        return self._name

    def park(self, vehicle: Vehicle) -> Ticket:
        if vehicle.license_plate in self._active_tickets:
            raise RuntimeError(f"{vehicle.license_plate} is already parked")

        spot = self._find_spot(vehicle)
        if spot is None:
            raise RuntimeError(f"No available spot for {vehicle.vehicle_type.value}")

        spot.assign(vehicle)
        ticket = Ticket(vehicle, spot)
        self._active_tickets[vehicle.license_plate] = ticket
        print(f"Parked {vehicle} at {spot.spot_id} → {ticket.ticket_id}")
        return ticket

    def unpark(self, ticket: Ticket) -> Payment:
        if not ticket.is_active:
            raise RuntimeError(f"{ticket.ticket_id} is already closed")

        ticket.checkout()
        ticket.spot.release()
        del self._active_tickets[ticket.vehicle.license_plate]

        fee     = self._fee_strategy.calculate(ticket)
        payment = Payment(ticket=ticket, amount=fee)
        print(f"Unparked {ticket.vehicle} | Duration: {ticket.duration_hours():.2f}h | Fee: ₹{fee:.2f}")
        return payment

    def available_spots(self, spot_type: Optional[SpotType] = None) -> int:
        return sum(f.available_count(spot_type) for f in self._floors)

    def status(self) -> None:
        print(f"\n=== {self._name} Status ===")
        for floor in self._floors:
            print(f"  {floor}")
            for spot_type in SpotType:
                count = floor.available_count(spot_type)
                print(f"    {spot_type.value:10s}: {count} available")
        print(f"  Total active tickets: {len(self._active_tickets)}\n")

    def _find_spot(self, vehicle: Vehicle) -> Optional[ParkingSpot]:
        for floor in self._floors:
            spot = floor.get_available_spot(vehicle)
            if spot:
                return spot
        return None


# ─── Builder for ParkingLot ───────────────────────────────────────────────────

class ParkingLotBuilder:
    def __init__(self, name: str):
        self._name    = name
        self._floors: list[Floor] = []
        self._fee_strategy: Optional[FeeStrategy] = None
        self._floor_counter = 0

    def add_floor(self, compact: int = 0, regular: int = 0, large: int = 0) -> ParkingLotBuilder:
        self._floor_counter += 1
        fn    = self._floor_counter
        spots = []
        for i in range(compact):
            spots.append(ParkingSpot(f"F{fn}C{i+1:02d}", SpotType.COMPACT))
        for i in range(regular):
            spots.append(ParkingSpot(f"F{fn}R{i+1:02d}", SpotType.REGULAR))
        for i in range(large):
            spots.append(ParkingSpot(f"F{fn}L{i+1:02d}", SpotType.LARGE))
        self._floors.append(Floor(fn, spots))
        return self

    def with_fee_strategy(self, strategy: FeeStrategy) -> ParkingLotBuilder:
        self._fee_strategy = strategy
        return self

    def build(self) -> ParkingLot:
        ParkingLot.reset()   # reset singleton for fresh build
        return ParkingLot(self._name, self._floors, self._fee_strategy)


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Build the parking lot
    lot = (ParkingLotBuilder("City Center Parking")
           .add_floor(compact=5, regular=10, large=3)
           .add_floor(compact=5, regular=10, large=3)
           .with_fee_strategy(TieredRateStrategy())
           .build())

    lot.status()

    # Create vehicles via factory
    bike  = VehicleFactory.create(VehicleType.MOTORCYCLE, "MH01AB1234")
    car1  = VehicleFactory.create(VehicleType.CAR,        "MH02CD5678")
    car2  = VehicleFactory.create(VehicleType.CAR,        "MH03EF9012")
    truck = VehicleFactory.create(VehicleType.TRUCK,      "MH04GH3456")

    # Park vehicles
    t1 = lot.park(bike)
    t2 = lot.park(car1)
    t3 = lot.park(car2)
    t4 = lot.park(truck)

    lot.status()

    # Unpark vehicles
    p1 = lot.unpark(t1)
    p2 = lot.unpark(t2)

    print(p1)
    print(p2)

    lot.status()

    # Edge case: try to park already-parked vehicle
    try:
        lot.park(car2)
    except RuntimeError as e:
        print(f"Expected error: {e}")
```

---

## Key Design Decisions

### Why Singleton for ParkingLot?
There's exactly one physical parking lot. If two threads tried to create it independently, you'd have conflicting state. Singleton ensures a single consistent source of truth.

### Why Strategy for Fee Calculation?
Requirements change: peak hour pricing, member discounts, monthly passes. Strategy lets you swap in a new pricing rule without touching Ticket or ParkingLot.

### Why compatible_spots list on Vehicle?
Each vehicle type carries its own business rule about which spots it fits. Adding a new vehicle (e.g., `Van`) only requires a new subclass with its own `compatible_spots` — nothing else changes.

### Why prefer smallest fitting spot?
Efficiency — a motorcycle should take a compact spot, not waste a large one. The `compatible_spots` list is ordered smallest → largest, so `get_available_spot` naturally prefers the best fit.

---

## Class Diagram (Text)

```
ParkingLot (Singleton)
  │ uses
  ├──> Floor[]
  │      │ has
  │      └──> ParkingSpot[]
  │             │ holds (when occupied)
  │             └──> Vehicle
  │
  ├──> Ticket[] (active_tickets dict)
  │      │ references
  │      ├──> Vehicle
  │      └──> ParkingSpot
  │
  └──> FeeStrategy (injected)
         ├── FlatRateStrategy
         └── TieredRateStrategy

Vehicle (abstract)
  ├── Motorcycle
  ├── Car
  └── Truck

VehicleFactory ──creates──> Vehicle subclasses
ParkingLotBuilder ──builds──> ParkingLot
```

---

## Test Scenarios

| Scenario | Expected Result |
|----------|----------------|
| Park motorcycle | Goes to compact spot first |
| Park car | Goes to regular spot first |
| Park truck | Goes to large spot only |
| Park when full | RuntimeError: No available spot |
| Park same plate twice | RuntimeError: Already parked |
| Unpark → get fee | Fee = hours × rate |
| Unpark already-closed ticket | RuntimeError |
| Check availability | Correct counts per type |

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase3_LLD/Day19_Parking_Lot
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up

**Day 20: Library Management System** — Design a library with books, members, borrowing limits, fine calculation, and search capabilities.
