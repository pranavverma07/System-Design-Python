"""
Day 33: Movie Ticket Booking System — reference design

Run:  python solution.py

Highlights
  * Seat (physical, immutable) vs per-show availability (owned by the lock manager)
  * SeatLockManager: atomic, all-or-nothing, expiring holds (thread-safe)
  * BookingService facade: hold -> pay -> confirm / cancel
  * PricingStrategy + decorator-style surcharges
  * Injected clock and payment gateway -> fully testable
"""
import itertools
import threading
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


# --------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------
class BookingError(Exception):
    pass


class SeatUnavailable(BookingError):
    def __init__(self, seat_ids):
        super().__init__(f"seats unavailable: {sorted(seat_ids)}")
        self.seat_ids = list(seat_ids)


class HoldExpired(BookingError):
    pass


class PaymentFailed(BookingError):
    pass


# --------------------------------------------------------------------------
# Catalog entities (physical / descriptive: immutable)
# --------------------------------------------------------------------------
class SeatType(Enum):
    REGULAR = "regular"
    PREMIUM = "premium"
    RECLINER = "recliner"


@dataclass(frozen=True)
class Seat:
    row: str
    number: int
    seat_type: SeatType = SeatType.REGULAR

    @property
    def seat_id(self):
        return f"{self.row}{self.number}"


@dataclass(frozen=True)
class Movie:
    title: str
    minutes: int


class Screen:
    def __init__(self, name, layout):
        """layout: {"A": (10, SeatType.REGULAR), "B": (8, SeatType.PREMIUM)}"""
        self.name = name
        self.seats = {}
        for row, (count, seat_type) in layout.items():
            for n in range(1, count + 1):
                seat = Seat(row, n, seat_type)
                self.seats[seat.seat_id] = seat


@dataclass
class Show:
    show_id: str
    movie: Movie
    screen: Screen
    start: datetime

    def seat(self, seat_id):
        try:
            return self.screen.seats[seat_id]
        except KeyError:
            raise BookingError(f"no seat {seat_id} in {self.screen.name}") from None


class SeatStatus(Enum):
    AVAILABLE = "available"
    HELD = "held"
    BOOKED = "booked"


# --------------------------------------------------------------------------
# Concurrency boundary: the seat lock manager
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class SeatHold:
    hold_id: int
    show_id: str
    seat_ids: tuple
    user: str
    expires_at: float


class SeatLockManager:
    def __init__(self, clock=time.monotonic, hold_seconds=300):
        self._clock = clock
        self._hold_seconds = hold_seconds
        self._holds = {}       # (show_id, seat_id) -> SeatHold
        self._booked = {}      # (show_id, seat_id) -> user
        self._ids = itertools.count(1)
        self._lock = threading.Lock()

    # caller holds self._lock
    def _status(self, show_id, seat_id):
        if (show_id, seat_id) in self._booked:
            return SeatStatus.BOOKED
        hold = self._holds.get((show_id, seat_id))
        if hold is not None and hold.expires_at > self._clock():
            return SeatStatus.HELD
        return SeatStatus.AVAILABLE

    def status(self, show_id, seat_id):
        with self._lock:
            return self._status(show_id, seat_id)

    def hold(self, show_id, seat_ids, user):
        seat_ids = tuple(dict.fromkeys(seat_ids))
        if not seat_ids:
            raise ValueError("select at least one seat")
        with self._lock:
            taken = [s for s in seat_ids if self._status(show_id, s) is not SeatStatus.AVAILABLE]
            if taken:
                raise SeatUnavailable(taken)
            hold = SeatHold(next(self._ids), show_id, seat_ids, user,
                            self._clock() + self._hold_seconds)
            for s in seat_ids:
                self._holds[(show_id, s)] = hold
            return hold

    def _owns(self, hold):
        now = self._clock()
        return all(self._holds.get((hold.show_id, s)) == hold and hold.expires_at > now
                   for s in hold.seat_ids)

    def is_valid(self, hold):
        with self._lock:
            return self._owns(hold)

    def release(self, hold):
        with self._lock:
            for s in hold.seat_ids:
                if self._holds.get((hold.show_id, s)) == hold:
                    del self._holds[(hold.show_id, s)]

    def commit(self, hold):
        """HELD -> BOOKED atomically; fails if the hold lapsed."""
        with self._lock:
            if not self._owns(hold):
                raise HoldExpired(f"hold {hold.hold_id} is no longer valid")
            for s in hold.seat_ids:
                del self._holds[(hold.show_id, s)]
                self._booked[(hold.show_id, s)] = hold.user

    def unbook(self, show_id, seat_ids):
        with self._lock:
            for s in seat_ids:
                self._booked.pop((show_id, s), None)


# --------------------------------------------------------------------------
# Pricing (Strategy + decorator)
# --------------------------------------------------------------------------
class PricingStrategy(ABC):
    @abstractmethod
    def price(self, show, seats):
        ...


class SeatTypePricing(PricingStrategy):
    BASE = {SeatType.REGULAR: 200, SeatType.PREMIUM: 350, SeatType.RECLINER: 500}

    def price(self, show, seats):
        return sum(self.BASE[s.seat_type] for s in seats)


class WeekendSurcharge(PricingStrategy):
    def __init__(self, inner, pct=0.2):
        self.inner, self.pct = inner, pct

    def price(self, show, seats):
        base = self.inner.price(show, seats)
        return round(base * (1 + self.pct)) if show.start.weekday() >= 5 else base


# --------------------------------------------------------------------------
# Payments (injected)
# --------------------------------------------------------------------------
class PaymentGateway(ABC):
    @abstractmethod
    def charge(self, user, amount): ...

    @abstractmethod
    def refund(self, user, amount): ...


class FakeGateway(PaymentGateway):
    def __init__(self, fail_for=()):
        self.fail_for = set(fail_for)
        self.ledger = []

    def charge(self, user, amount):
        if user in self.fail_for:
            return False
        self.ledger.append(("charge", user, amount))
        return True

    def refund(self, user, amount):
        self.ledger.append(("refund", user, amount))


# --------------------------------------------------------------------------
# Booking + facade
# --------------------------------------------------------------------------
class BookingStatus(Enum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


@dataclass
class Booking:
    booking_id: int
    user: str
    show: Show
    seat_ids: tuple
    amount: int
    status: BookingStatus = BookingStatus.CONFIRMED


@dataclass
class BookingService:
    locks: SeatLockManager
    pricing: PricingStrategy
    gateway: PaymentGateway
    _ids: itertools.count = field(default_factory=lambda: itertools.count(1))

    def seat_map(self, show):
        return {sid: self.locks.status(show.show_id, sid) for sid in show.screen.seats}

    def hold(self, show, seat_ids, user):
        for sid in seat_ids:
            show.seat(sid)                      # validates the seat exists
        return self.locks.hold(show.show_id, seat_ids, user)

    def confirm(self, show, hold):
        if not self.locks.is_valid(hold):        # re-check: time passed during checkout
            raise HoldExpired("hold expired before payment")
        amount = self.pricing.price(show, [show.seat(s) for s in hold.seat_ids])
        if not self.gateway.charge(hold.user, amount):
            self.locks.release(hold)
            raise PaymentFailed(hold.user)
        try:
            self.locks.commit(hold)
        except HoldExpired:
            self.gateway.refund(hold.user, amount)   # paid too late: compensate
            raise
        return Booking(next(self._ids), hold.user, show, hold.seat_ids, amount)

    def cancel(self, booking):
        if booking.status is BookingStatus.CANCELLED:
            raise BookingError("already cancelled")
        booking.status = BookingStatus.CANCELLED
        self.locks.unbook(booking.show.show_id, booking.seat_ids)
        self.gateway.refund(booking.user, booking.amount)


# --------------------------------------------------------------------------
# Demo
# --------------------------------------------------------------------------
if __name__ == "__main__":
    class Clock:
        t = 0.0
        def __call__(self): return self.t

    clock = Clock()
    screen = Screen("Audi 1", {"A": (5, SeatType.REGULAR), "B": (3, SeatType.RECLINER)})
    show = Show("S1", Movie("Interstellar", 169), screen, datetime(2026, 12, 19, 21, 0))  # a Saturday
    service = BookingService(SeatLockManager(clock, hold_seconds=300),
                             WeekendSurcharge(SeatTypePricing(), 0.1), FakeGateway({"mallory"}))

    h = service.hold(show, ["B1", "B2"], "alice")
    try:
        service.hold(show, ["B2", "B3"], "bob")
    except SeatUnavailable as e:
        print("bob:", e)
    b = service.confirm(show, h)
    print(f"alice booked {b.seat_ids} for {b.amount}")

    h2 = service.hold(show, ["A1"], "carol")
    clock.t += 301
    try:
        service.confirm(show, h2)
    except HoldExpired as e:
        print("carol:", e)

    # race: 20 threads fight for A3
    winners = []
    def attempt(i):
        try:
            winners.append(service.hold(show, ["A3"], f"user{i}").user)
        except SeatUnavailable:
            pass
    ts = [threading.Thread(target=attempt, args=(i,)) for i in range(20)]
    for t in ts: t.start()
    for t in ts: t.join()
    print("A3 race winners:", winners)

    print({k: v.value for k, v in service.seat_map(show).items()})
