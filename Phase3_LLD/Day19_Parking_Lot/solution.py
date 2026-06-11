"""
Day 19: Parking Lot System — Complete Solution
==============================================
Patterns used: Singleton, Factory, Strategy, Builder
Run this file directly to see the demo.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum, auto
from typing import Optional


# =============================================================================
# Enums
# =============================================================================

class VehicleType(Enum):
    MOTORCYCLE = "motorcycle"
    CAR        = "car"
    TRUCK      = "truck"


class SpotType(Enum):
    COMPACT = "compact"
    REGULAR = "regular"
    LARGE   = "large"


class SpotStatus(Enum):
    AVAILABLE = auto()
    OCCUPIED  = auto()


class TicketStatus(Enum):
    ACTIVE = auto()
    PAID   = auto()


# =============================================================================
# Vehicle Hierarchy
# =============================================================================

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


# =============================================================================
# Factory
# =============================================================================

class VehicleFactory:
    _registry: dict[VehicleType, type[Vehicle]] = {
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

    @classmethod
    def register(cls, vehicle_type: VehicleType, klass: type[Vehicle]) -> None:
        cls._registry[vehicle_type] = klass


# =============================================================================
# Parking Spot
# =============================================================================

class ParkingSpot:
    def __init__(self, spot_id: str, spot_type: SpotType):
        self._spot_id   = spot_id
        self._spot_type = spot_type
        self._status    = SpotStatus.AVAILABLE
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

    @property
    def current_vehicle(self) -> Optional[Vehicle]:
        return self._vehicle

    def can_fit(self, vehicle: Vehicle) -> bool:
        return self._spot_type in vehicle.compatible_spots

    def assign(self, vehicle: Vehicle) -> None:
        if not self.is_available:
            raise RuntimeError(f"Spot {self._spot_id} is already occupied")
        if not self.can_fit(vehicle):
            raise RuntimeError(
                f"{vehicle.vehicle_type.value} cannot park in {self._spot_type.value} spot"
            )
        self._vehicle = vehicle
        self._status  = SpotStatus.OCCUPIED

    def release(self) -> None:
        self._vehicle = None
        self._status  = SpotStatus.AVAILABLE

    def __repr__(self):
        state = "FREE" if self.is_available else f"TAKEN by {self._vehicle}"
        return f"Spot({self._spot_id}, {self._spot_type.value}, {state})"


# =============================================================================
# Ticket
# =============================================================================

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
            raise RuntimeError(f"Ticket {self._ticket_id} is already closed")
        self._exit_time = datetime.now()
        self._status    = TicketStatus.PAID
        return self._exit_time - self._entry_time

    def duration_hours(self) -> float:
        end   = self._exit_time or datetime.now()
        delta = end - self._entry_time
        return max(delta.total_seconds() / 3600, 1 / 60)  # minimum 1 minute billing

    def __repr__(self):
        return (f"Ticket({self._ticket_id} | {self._vehicle.license_plate} | "
                f"Spot {self._spot.spot_id} | {self._status.name})")


# =============================================================================
# Fee Strategy (Strategy Pattern)
# =============================================================================

class FeeStrategy(ABC):
    @abstractmethod
    def calculate(self, ticket: Ticket) -> float:
        pass


class FlatRateStrategy(FeeStrategy):
    def __init__(self, rate_per_hour: float = 50.0):
        self._rate = rate_per_hour

    def calculate(self, ticket: Ticket) -> float:
        return round(ticket.duration_hours() * self._rate, 2)


class TieredRateStrategy(FeeStrategy):
    RATES = {
        VehicleType.MOTORCYCLE: 20.0,
        VehicleType.CAR:        50.0,
        VehicleType.TRUCK:      100.0,
    }

    def calculate(self, ticket: Ticket) -> float:
        rate = self.RATES[ticket.vehicle.vehicle_type]
        return round(ticket.duration_hours() * rate, 2)


class PeakHourStrategy(FeeStrategy):
    """Double rate during 8-10am and 5-8pm."""
    BASE_RATES = {
        VehicleType.MOTORCYCLE: 20.0,
        VehicleType.CAR:        50.0,
        VehicleType.TRUCK:      100.0,
    }

    def _is_peak(self, dt: datetime) -> bool:
        hour = dt.hour
        return (8 <= hour < 10) or (17 <= hour < 20)

    def calculate(self, ticket: Ticket) -> float:
        rate       = self.BASE_RATES[ticket.vehicle.vehicle_type]
        multiplier = 2.0 if self._is_peak(ticket.entry_time) else 1.0
        return round(ticket.duration_hours() * rate * multiplier, 2)


# =============================================================================
# Payment
# =============================================================================

@dataclass
class Payment:
    ticket:  Ticket
    amount:  float
    paid_at: datetime = field(default_factory=datetime.now)

    def receipt(self) -> str:
        lines = [
            "=" * 40,
            f"  RECEIPT — {self.ticket.ticket_id}",
            "=" * 40,
            f"  Vehicle   : {self.ticket.vehicle}",
            f"  Spot      : {self.ticket.spot.spot_id}",
            f"  Entry     : {self.ticket.entry_time.strftime('%Y-%m-%d %H:%M:%S')}",
            f"  Exit      : {self.paid_at.strftime('%Y-%m-%d %H:%M:%S')}",
            f"  Duration  : {self.ticket.duration_hours():.2f} hours",
            f"  Amount    : Rs.{self.amount:.2f}",
            "=" * 40,
        ]
        return "\n".join(lines)


# =============================================================================
# Floor
# =============================================================================

class Floor:
    def __init__(self, floor_number: int, spots: list[ParkingSpot]):
        self._floor_number = floor_number
        self._spots        = spots

    @property
    def floor_number(self) -> int:
        return self._floor_number

    def get_available_spot(self, vehicle: Vehicle) -> Optional[ParkingSpot]:
        for spot_type in vehicle.compatible_spots:
            for spot in self._spots:
                if spot.spot_type == spot_type and spot.is_available:
                    return spot
        return None

    def available_count(self, spot_type: Optional[SpotType] = None) -> int:
        if spot_type:
            return sum(1 for s in self._spots if s.spot_type == spot_type and s.is_available)
        return sum(1 for s in self._spots if s.is_available)

    def total_count(self, spot_type: Optional[SpotType] = None) -> int:
        if spot_type:
            return sum(1 for s in self._spots if s.spot_type == spot_type)
        return len(self._spots)

    def __repr__(self):
        avail = self.available_count()
        total = len(self._spots)
        return f"Floor {self._floor_number} ({avail}/{total} available)"


# =============================================================================
# Parking Lot (Singleton)
# =============================================================================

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
        self._name          = name
        self._floors        = floors
        self._fee_strategy  = fee_strategy or TieredRateStrategy()
        self._active_tickets: dict[str, Ticket] = {}  # license_plate → Ticket
        self._initialized   = True

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    @property
    def name(self) -> str:
        return self._name

    def set_fee_strategy(self, strategy: FeeStrategy) -> None:
        self._fee_strategy = strategy

    def park(self, vehicle: Vehicle) -> Ticket:
        if vehicle.license_plate in self._active_tickets:
            raise RuntimeError(
                f"{vehicle.license_plate} is already parked (ticket: "
                f"{self._active_tickets[vehicle.license_plate].ticket_id})"
            )
        spot = self._find_spot(vehicle)
        if spot is None:
            raise RuntimeError(
                f"No available spot for {vehicle.vehicle_type.value}. Parking is full."
            )
        spot.assign(vehicle)
        ticket = Ticket(vehicle, spot)
        self._active_tickets[vehicle.license_plate] = ticket
        print(f"[PARK]   {vehicle} → {spot.spot_id} | Ticket: {ticket.ticket_id}")
        return ticket

    def unpark(self, ticket: Ticket) -> Payment:
        if not ticket.is_active:
            raise RuntimeError(f"Ticket {ticket.ticket_id} is already closed")
        ticket.checkout()
        ticket.spot.release()
        self._active_tickets.pop(ticket.vehicle.license_plate, None)
        fee     = self._fee_strategy.calculate(ticket)
        payment = Payment(ticket=ticket, amount=fee)
        print(f"[UNPARK] {ticket.vehicle} | {ticket.duration_hours():.4f}h | Rs.{fee:.2f}")
        return payment

    def available_spots(self, spot_type: Optional[SpotType] = None) -> int:
        return sum(f.available_count(spot_type) for f in self._floors)

    def total_spots(self, spot_type: Optional[SpotType] = None) -> int:
        return sum(f.total_count(spot_type) for f in self._floors)

    def status(self) -> None:
        print(f"\n{'=' * 45}")
        print(f"  {self._name}")
        print(f"{'=' * 45}")
        for floor in self._floors:
            print(f"  {floor}")
            for stype in SpotType:
                avail = floor.available_count(stype)
                total = floor.total_count(stype)
                bar   = "#" * (total - avail) + "." * avail
                print(f"    {stype.value:10s} [{bar}] {avail}/{total}")
        active = len(self._active_tickets)
        print(f"  Active tickets: {active}")
        print(f"{'=' * 45}\n")

    def _find_spot(self, vehicle: Vehicle) -> Optional[ParkingSpot]:
        for floor in self._floors:
            spot = floor.get_available_spot(vehicle)
            if spot:
                return spot
        return None


# =============================================================================
# Builder
# =============================================================================

class ParkingLotBuilder:
    def __init__(self, name: str):
        self._name          = name
        self._floors:       list[Floor] = []
        self._fee_strategy: Optional[FeeStrategy] = None
        self._floor_counter = 0

    def add_floor(self, compact: int = 0, regular: int = 0,
                  large: int = 0) -> ParkingLotBuilder:
        self._floor_counter += 1
        fn    = self._floor_counter
        spots: list[ParkingSpot] = []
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
        ParkingLot.reset()
        return ParkingLot(self._name, self._floors, self._fee_strategy)


# =============================================================================
# Demo / Test Scenarios
# =============================================================================

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  PARKING LOT SYSTEM DEMO")
    print("=" * 50)

    # ── Build lot ──────────────────────────────────────
    lot = (ParkingLotBuilder("City Center Parking")
           .add_floor(compact=3, regular=5, large=2)
           .add_floor(compact=3, regular=5, large=2)
           .with_fee_strategy(TieredRateStrategy())
           .build())

    lot.status()

    # ── Scenario 1: Normal park & unpark ──────────────
    print("--- Scenario 1: Normal park & unpark ---")
    bike  = VehicleFactory.create(VehicleType.MOTORCYCLE, "MH01AB1234")
    car1  = VehicleFactory.create(VehicleType.CAR,        "MH02CD5678")
    truck = VehicleFactory.create(VehicleType.TRUCK,      "MH04GH3456")

    t_bike  = lot.park(bike)
    t_car   = lot.park(car1)
    t_truck = lot.park(truck)

    lot.status()

    pay1 = lot.unpark(t_bike)
    print(pay1.receipt())

    # ── Scenario 2: Double-park same vehicle ──────────
    print("\n--- Scenario 2: Double-park same vehicle ---")
    car2 = VehicleFactory.create(VehicleType.CAR, "MH02CD5678")  # same plate as car1
    try:
        lot.park(car2)
    except RuntimeError as e:
        print(f"Caught expected error: {e}")

    # ── Scenario 3: Fill all large spots ──────────────
    print("\n--- Scenario 3: Fill all large spots ---")
    trucks = [VehicleFactory.create(VehicleType.TRUCK, f"TRK{i:03d}") for i in range(4)]
    tickets = []
    for t in trucks:
        try:
            tickets.append(lot.park(t))
        except RuntimeError as e:
            print(f"Caught expected error: {e}")

    lot.status()

    # ── Scenario 4: Flat rate strategy swap ───────────
    print("\n--- Scenario 4: Change to flat rate strategy ---")
    lot.set_fee_strategy(FlatRateStrategy(rate_per_hour=30.0))
    car3  = VehicleFactory.create(VehicleType.CAR, "KA01XY9999")
    t_c3  = lot.park(car3)
    pay3  = lot.unpark(t_c3)
    print(pay3.receipt())

    # ── Scenario 5: Unpark already-closed ticket ───────
    print("\n--- Scenario 5: Unpark already-closed ticket ---")
    try:
        lot.unpark(t_bike)  # t_bike was already checked out
    except RuntimeError as e:
        print(f"Caught expected error: {e}")

    print("\nAll scenarios completed.")
