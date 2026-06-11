"""
Day 21: Hotel Booking System — Complete Solution
================================================
Patterns used: Singleton, Strategy (cancellation), Observer
Run this file directly to see the demo.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date, timedelta, datetime
from enum import Enum, auto
from typing import Optional
import uuid


# =============================================================================
# Enums
# =============================================================================

class RoomType(Enum):
    SINGLE = "single"
    DOUBLE = "double"
    SUITE  = "suite"


class RoomStatus(Enum):
    AVAILABLE   = auto()
    OCCUPIED    = auto()
    MAINTENANCE = auto()


class BookingStatus(Enum):
    CONFIRMED   = auto()
    CHECKED_IN  = auto()
    CHECKED_OUT = auto()
    CANCELLED   = auto()


# =============================================================================
# Cancellation Strategy
# =============================================================================

class CancellationPolicy(ABC):
    @abstractmethod
    def fee(self, booking: "Booking") -> float:
        """Returns the cancellation fee to charge."""
        pass


class FreeCancellation(CancellationPolicy):
    """No fee if cancelled more than 24h before check-in."""
    def fee(self, booking: "Booking") -> float:
        hours_until = (datetime.combine(booking.check_in, datetime.min.time())
                       - datetime.now()).total_seconds() / 3600
        if hours_until >= 24:
            return 0.0
        return booking.room_charge() * 0.5   # 50% fee within 24h


class NonRefundable(CancellationPolicy):
    """Full charge on cancellation."""
    def fee(self, booking: "Booking") -> float:
        return booking.room_charge()


class FlexiblePolicy(CancellationPolicy):
    """Free if > 48h away, 1 night fee if 24–48h, full fee if < 24h."""
    def fee(self, booking: "Booking") -> float:
        hours_until = (datetime.combine(booking.check_in, datetime.min.time())
                       - datetime.now()).total_seconds() / 3600
        if hours_until >= 48:
            return 0.0
        if hours_until >= 24:
            return booking.room.nightly_rate
        return booking.room_charge()


# =============================================================================
# Service Items & Room Service
# =============================================================================

@dataclass
class ServiceItem:
    name:     str
    price:    float
    quantity: int = 1

    def subtotal(self) -> float:
        return self.price * self.quantity


class RoomServiceOrder:
    def __init__(self, booking_id: str):
        self._order_id  = str(uuid.uuid4())[:6].upper()
        self._booking_id = booking_id
        self._items: list[ServiceItem] = []
        self._ordered_at = datetime.now()

    @property
    def order_id(self) -> str:
        return self._order_id

    def add_item(self, item: ServiceItem) -> None:
        self._items.append(item)

    def total(self) -> float:
        return sum(i.subtotal() for i in self._items)

    def __repr__(self):
        items_str = ", ".join(f"{i.name}×{i.quantity}" for i in self._items)
        return f"Order({self._order_id} | {items_str} | Rs.{self.total():.2f})"


# =============================================================================
# Bill
# =============================================================================

class Bill:
    def __init__(self, booking: "Booking"):
        self._booking       = booking
        self._generated_at  = datetime.now()

    @property
    def room_charge(self) -> float:
        return self._booking.room_charge()

    @property
    def service_charge(self) -> float:
        return self._booking.service_charge()

    @property
    def total(self) -> float:
        return self.room_charge + self.service_charge

    def print_receipt(self) -> None:
        b = self._booking
        print("\n" + "=" * 50)
        print(f"  HOTEL BILL — Booking {b.booking_id}")
        print("=" * 50)
        print(f"  Guest    : {b.guest.name}")
        print(f"  Room     : {b.room.room_number} ({b.room.room_type.value})")
        print(f"  Check-in : {b.check_in}")
        print(f"  Check-out: {b.check_out}")
        print(f"  Nights   : {b.nights()}")
        print(f"  Rate/night: Rs.{b.room.nightly_rate:.2f}")
        print(f"  Room charge : Rs.{self.room_charge:.2f}")
        if b.service_orders:
            print(f"\n  Room Service:")
            for order in b.service_orders:
                for item in order._items:
                    print(f"    {item.name:25s} ×{item.quantity}  Rs.{item.subtotal():.2f}")
            print(f"  Service charge: Rs.{self.service_charge:.2f}")
        print(f"\n  TOTAL       : Rs.{self.total:.2f}")
        print("=" * 50 + "\n")


# =============================================================================
# Guest
# =============================================================================

class Guest:
    def __init__(self, guest_id: str, name: str, email: str, phone: str = ""):
        self._guest_id = guest_id
        self._name     = name
        self._email    = email
        self._phone    = phone

    @property
    def guest_id(self) -> str:
        return self._guest_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def email(self) -> str:
        return self._email

    def __repr__(self):
        return f"Guest({self._guest_id} | {self._name})"


# =============================================================================
# Room
# =============================================================================

class Room:
    NIGHTLY_RATES = {
        RoomType.SINGLE: 2000.0,
        RoomType.DOUBLE: 3500.0,
        RoomType.SUITE:  8000.0,
    }

    def __init__(self, room_number: str, room_type: RoomType,
                 nightly_rate: Optional[float] = None):
        self._room_number  = room_number
        self._room_type    = room_type
        self._nightly_rate = nightly_rate or self.NIGHTLY_RATES[room_type]
        self._status       = RoomStatus.AVAILABLE
        self._bookings: list[Booking] = []

    @property
    def room_number(self) -> str:
        return self._room_number

    @property
    def room_type(self) -> RoomType:
        return self._room_type

    @property
    def nightly_rate(self) -> float:
        return self._nightly_rate

    @property
    def status(self) -> RoomStatus:
        return self._status

    def set_maintenance(self) -> None:
        self._status = RoomStatus.MAINTENANCE

    def set_available(self) -> None:
        self._status = RoomStatus.AVAILABLE

    def is_available(self, check_in: date, check_out: date) -> bool:
        if self._status == RoomStatus.MAINTENANCE:
            return False
        for b in self._bookings:
            if b.status in (BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN):
                if check_in < b.check_out and check_out > b.check_in:
                    return False
        return True

    def add_booking(self, booking: "Booking") -> None:
        self._bookings.append(booking)

    def __repr__(self):
        return f"Room({self._room_number}, {self._room_type.value}, Rs.{self._nightly_rate}/night)"


# =============================================================================
# Booking
# =============================================================================

class Booking:
    def __init__(self, guest: Guest, room: Room,
                 check_in: date, check_out: date,
                 cancellation_policy: Optional[CancellationPolicy] = None):
        self._booking_id  = str(uuid.uuid4())[:8].upper()
        self._guest       = guest
        self._room        = room
        self._check_in    = check_in
        self._check_out   = check_out
        self._status      = BookingStatus.CONFIRMED
        self._cancel_policy = cancellation_policy or FreeCancellation()
        self._service_orders: list[RoomServiceOrder] = []
        self._created_at  = datetime.now()

    @property
    def booking_id(self) -> str:
        return self._booking_id

    @property
    def guest(self) -> Guest:
        return self._guest

    @property
    def room(self) -> Room:
        return self._room

    @property
    def check_in(self) -> date:
        return self._check_in

    @property
    def check_out(self) -> date:
        return self._check_out

    @property
    def status(self) -> BookingStatus:
        return self._status

    @property
    def service_orders(self) -> list[RoomServiceOrder]:
        return list(self._service_orders)

    def nights(self) -> int:
        return (self._check_out - self._check_in).days

    def room_charge(self) -> float:
        return self.nights() * self._room.nightly_rate

    def service_charge(self) -> float:
        return sum(o.total() for o in self._service_orders)

    def total_charge(self) -> float:
        return self.room_charge() + self.service_charge()

    def add_service_order(self, order: RoomServiceOrder) -> None:
        self._service_orders.append(order)

    def check_in_guest(self) -> None:
        if self._status != BookingStatus.CONFIRMED:
            raise RuntimeError(f"Cannot check in: booking is {self._status.name}")
        self._status = BookingStatus.CHECKED_IN

    def check_out_guest(self) -> Bill:
        if self._status != BookingStatus.CHECKED_IN:
            raise RuntimeError(f"Cannot check out: booking is {self._status.name}")
        self._status = BookingStatus.CHECKED_OUT
        return Bill(self)

    def cancel(self) -> float:
        if self._status in (BookingStatus.CHECKED_IN, BookingStatus.CHECKED_OUT):
            raise RuntimeError(f"Cannot cancel: already {self._status.name}")
        if self._status == BookingStatus.CANCELLED:
            raise RuntimeError("Booking already cancelled")
        fee           = self._cancel_policy.fee(self)
        self._status  = BookingStatus.CANCELLED
        return fee

    def __repr__(self):
        return (f"Booking({self._booking_id} | {self._guest.name} | "
                f"Room {self._room.room_number} | "
                f"{self._check_in}→{self._check_out} | {self._status.name})")


# =============================================================================
# Observer
# =============================================================================

class HotelObserver(ABC):
    @abstractmethod
    def on_booking(self, booking: Booking) -> None:
        pass

    @abstractmethod
    def on_cancellation(self, booking: Booking, fee: float) -> None:
        pass

    @abstractmethod
    def on_checkout(self, bill: Bill) -> None:
        pass


class ConsoleHotelLogger(HotelObserver):
    def on_booking(self, booking: Booking) -> None:
        print(f"[EVENT] New booking: {booking.booking_id} | "
              f"{booking.guest.name} | Room {booking.room.room_number} | "
              f"{booking.check_in}→{booking.check_out}")

    def on_cancellation(self, booking: Booking, fee: float) -> None:
        print(f"[EVENT] Cancelled: {booking.booking_id} | Fee: Rs.{fee:.2f}")

    def on_checkout(self, bill: Bill) -> None:
        print(f"[EVENT] Checkout: {bill._booking.booking_id} | "
              f"Total: Rs.{bill.total:.2f}")


# =============================================================================
# Hotel (Singleton)
# =============================================================================

class Hotel:
    _instance: Optional["Hotel"] = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, name: str = "Grand Hotel",
                 cancellation_policy: Optional[CancellationPolicy] = None):
        if hasattr(self, "_initialized"):
            return
        self._name     = name
        self._policy   = cancellation_policy or FreeCancellation()
        self._rooms:    list[Room]              = []
        self._bookings: dict[str, Booking]      = {}
        self._observers: list[HotelObserver]   = [ConsoleHotelLogger()]
        self._initialized = True

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    @property
    def name(self) -> str:
        return self._name

    # ── Room setup ──────────────────────────────────────────────────────────
    def add_room(self, room: Room) -> None:
        self._rooms.append(room)

    # ── Search ─────────────────────────────────────────────────────────────
    def search_rooms(self, room_type: RoomType,
                     check_in: date, check_out: date) -> list[Room]:
        if check_in >= check_out:
            raise ValueError("check_in must be before check_out")
        return [r for r in self._rooms
                if r.room_type == room_type and r.is_available(check_in, check_out)]

    def all_available(self, check_in: date, check_out: date) -> list[Room]:
        return [r for r in self._rooms if r.is_available(check_in, check_out)]

    # ── Book ────────────────────────────────────────────────────────────────
    def book(self, guest: Guest, room: Room,
             check_in: date, check_out: date) -> Booking:
        if not room.is_available(check_in, check_out):
            raise RuntimeError(
                f"Room {room.room_number} is not available "
                f"from {check_in} to {check_out}"
            )
        booking = Booking(guest, room, check_in, check_out, self._policy)
        room.add_booking(booking)
        self._bookings[booking.booking_id] = booking

        for obs in self._observers:
            obs.on_booking(booking)

        return booking

    # ── Check-in ────────────────────────────────────────────────────────────
    def check_in(self, booking_id: str) -> None:
        booking = self._get_booking(booking_id)
        booking.check_in_guest()
        booking.room._status = RoomStatus.OCCUPIED
        print(f"[CHECK-IN]  {booking.guest.name} → Room {booking.room.room_number}")

    # ── Room Service ────────────────────────────────────────────────────────
    def order_service(self, booking_id: str,
                      items: list[ServiceItem]) -> RoomServiceOrder:
        booking = self._get_booking(booking_id)
        if booking.status != BookingStatus.CHECKED_IN:
            raise RuntimeError("Room service only available for checked-in guests")
        order = RoomServiceOrder(booking_id)
        for item in items:
            order.add_item(item)
        booking.add_service_order(order)
        print(f"[SERVICE]   {booking.guest.name}: {order}")
        return order

    # ── Check-out ───────────────────────────────────────────────────────────
    def check_out(self, booking_id: str) -> Bill:
        booking = self._get_booking(booking_id)
        bill    = booking.check_out_guest()
        booking.room._status = RoomStatus.AVAILABLE
        print(f"[CHECK-OUT] {booking.guest.name} | "
              f"Total: Rs.{bill.total:.2f}")

        for obs in self._observers:
            obs.on_checkout(bill)

        return bill

    # ── Cancel ──────────────────────────────────────────────────────────────
    def cancel(self, booking_id: str) -> float:
        booking = self._get_booking(booking_id)
        fee     = booking.cancel()
        print(f"[CANCEL]    Booking {booking_id} cancelled | Fee: Rs.{fee:.2f}")

        for obs in self._observers:
            obs.on_cancellation(booking, fee)

        return fee

    # ── Status ──────────────────────────────────────────────────────────────
    def status(self) -> None:
        print(f"\n{'=' * 55}")
        print(f"  {self._name}")
        print(f"{'=' * 55}")
        occupied = sum(1 for r in self._rooms if r.status == RoomStatus.OCCUPIED)
        print(f"  Total rooms   : {len(self._rooms)}")
        print(f"  Occupied now  : {occupied}")
        print(f"  Total bookings: {len(self._bookings)}")
        confirmed = sum(1 for b in self._bookings.values()
                        if b.status == BookingStatus.CONFIRMED)
        print(f"  Confirmed     : {confirmed}")
        print(f"\n  Rooms:")
        for room in self._rooms:
            print(f"    {room.room_number:5s} {room.room_type.value:8s} "
                  f"Rs.{room.nightly_rate:7.2f}/night  {room.status.name}")
        print(f"{'=' * 55}\n")

    # ── Helper ──────────────────────────────────────────────────────────────
    def _get_booking(self, booking_id: str) -> Booking:
        booking = self._bookings.get(booking_id)
        if not booking:
            raise ValueError(f"Booking '{booking_id}' not found")
        return booking


# =============================================================================
# Demo
# =============================================================================

if __name__ == "__main__":
    print("=" * 55)
    print("  HOTEL BOOKING SYSTEM DEMO")
    print("=" * 55)

    Hotel.reset()
    hotel = Hotel("Grand Palace Hotel")

    # ── Add rooms ───────────────────────────────────────────────────────────
    rooms_config = [
        ("101", RoomType.SINGLE), ("102", RoomType.SINGLE),
        ("201", RoomType.DOUBLE), ("202", RoomType.DOUBLE),
        ("301", RoomType.SUITE),
    ]
    for num, rtype in rooms_config:
        hotel.add_room(Room(num, rtype))

    hotel.status()

    # ── Guests ─────────────────────────────────────────────────────────────
    alice = Guest("G001", "Alice Sharma",  "alice@mail.com")
    bob   = Guest("G002", "Bob Patel",    "bob@mail.com")
    carol = Guest("G003", "Carol Singh",  "carol@mail.com")

    # ── Scenario 1: Search and book ────────────────────────────────────────
    print("--- Scenario 1: Search and book ---")
    today     = date.today()
    tomorrow  = today + timedelta(days=1)
    in3days   = today + timedelta(days=3)
    in5days   = today + timedelta(days=5)

    available_doubles = hotel.search_rooms(RoomType.DOUBLE, tomorrow, in3days)
    print(f"Available doubles ({tomorrow}→{in3days}): {[r.room_number for r in available_doubles]}")

    b1 = hotel.book(alice, available_doubles[0], tomorrow, in3days)   # 2 nights
    b2 = hotel.book(bob,   available_doubles[1], tomorrow, in5days)   # 4 nights

    # ── Scenario 2: Double-booking attempt ────────────────────────────────
    print("\n--- Scenario 2: Double-book attempt ---")
    try:
        hotel.book(carol, available_doubles[0], tomorrow, in3days)
    except RuntimeError as e:
        print(f"Expected error: {e}")

    # ── Scenario 3: Check-in and room service ─────────────────────────────
    print("\n--- Scenario 3: Check-in + room service ---")
    hotel.check_in(b1.booking_id)

    hotel.order_service(b1.booking_id, [
        ServiceItem("Club Sandwich",  350.0, 2),
        ServiceItem("Fresh Juice",    120.0, 1),
        ServiceItem("Mineral Water",   50.0, 3),
    ])

    hotel.order_service(b1.booking_id, [
        ServiceItem("Late Checkout Fee", 500.0, 1),
    ])

    # ── Scenario 4: Check-out and bill ────────────────────────────────────
    print("\n--- Scenario 4: Check-out and bill ---")
    bill = hotel.check_out(b1.booking_id)
    bill.print_receipt()

    # ── Scenario 5: Cancellation ──────────────────────────────────────────
    print("\n--- Scenario 5: Cancel bob's booking ---")
    suite_booking = hotel.book(carol, hotel._rooms[4], in3days, in5days)
    fee = hotel.cancel(suite_booking.booking_id)
    print(f"Cancellation fee: Rs.{fee:.2f}")

    # ── Scenario 6: Room in maintenance ───────────────────────────────────
    print("\n--- Scenario 6: Room maintenance ---")
    hotel._rooms[0].set_maintenance()
    avail = hotel.search_rooms(RoomType.SINGLE, in3days, in5days)
    print(f"Available singles after maintenance: {[r.room_number for r in avail]}")

    hotel.status()
    print("All scenarios completed.")
