"""
Day 35: Ride Sharing — reference design

Run:  python solution.py

  * Trip state machine with a transition table and audit history
  * DriverIndex: grid-cell spatial index for nearby lookups
  * MatchingStrategy: nearest / best-rated-nearby; sequential offers with declines
  * FareCalculator + SurgePolicy; the quote is locked at request time
  * Compare-and-set driver assignment (no double booking of drivers)
"""
import itertools
import math
import threading
from abc import ABC, abstractmethod
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum


class InvalidTransition(Exception):
    pass


class NoDriverAvailable(Exception):
    pass


# ----------------------------------------------------------------- basics --
@dataclass(frozen=True)
class Location:
    x: float          # km on a flat city grid keeps the maths simple
    y: float

    def distance_to(self, other):
        return math.hypot(self.x - other.x, self.y - other.y)


class VehicleType(Enum):
    ECONOMY = "economy"
    PREMIUM = "premium"
    XL = "xl"


class DriverStatus(Enum):
    OFFLINE = "offline"
    AVAILABLE = "available"
    ON_TRIP = "on_trip"


@dataclass(eq=False)
class Driver:
    driver_id: str
    vehicle: VehicleType
    location: Location
    rating: float = 5.0
    status: DriverStatus = DriverStatus.OFFLINE
    lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def try_reserve(self):
        """Compare-and-set: AVAILABLE -> ON_TRIP, exactly once."""
        with self.lock:
            if self.status is not DriverStatus.AVAILABLE:
                return False
            self.status = DriverStatus.ON_TRIP
            return True

    def free(self):
        with self.lock:
            self.status = DriverStatus.AVAILABLE


# ---------------------------------------------------------- spatial index --
class DriverIndex:
    def __init__(self, cell_km=1.0):
        self.cell_km = cell_km
        self._cells = defaultdict(set)
        self._where = {}

    def _cell(self, loc):
        return (math.floor(loc.x / self.cell_km), math.floor(loc.y / self.cell_km))

    def update(self, driver, loc):
        old = self._where.get(driver.driver_id)
        new = self._cell(loc)
        if old is not None and old != new:
            self._cells[old].discard(driver)
        self._cells[new].add(driver)
        self._where[driver.driver_id] = new
        driver.location = loc

    def nearby(self, loc, rings=1):
        cx, cy = self._cell(loc)
        out = []
        for dx in range(-rings, rings + 1):
            for dy in range(-rings, rings + 1):
                out.extend(self._cells.get((cx + dx, cy + dy), ()))
        return out


# --------------------------------------------------------------- matching --
class MatchingStrategy(ABC):
    @abstractmethod
    def rank(self, pickup, candidates):
        ...


class NearestDriver(MatchingStrategy):
    def rank(self, pickup, candidates):
        return sorted(candidates, key=lambda d: (d.location.distance_to(pickup), d.driver_id))


class BestRatedNearby(MatchingStrategy):
    def __init__(self, radius_km=2.0):
        self.radius_km = radius_km

    def rank(self, pickup, candidates):
        near = [d for d in candidates if d.location.distance_to(pickup) <= self.radius_km]
        return sorted(near, key=lambda d: (-d.rating, d.location.distance_to(pickup)))


# ---------------------------------------------------------------- pricing --
@dataclass(frozen=True)
class RateCard:
    base: float
    per_km: float
    per_min: float
    minimum: float


RATES = {
    VehicleType.ECONOMY: RateCard(2.0, 1.0, 0.2, 5.0),
    VehicleType.PREMIUM: RateCard(4.0, 2.0, 0.4, 10.0),
    VehicleType.XL: RateCard(3.0, 1.5, 0.3, 8.0),
}


class SurgePolicy:
    def __init__(self, cap=3.0):
        self.cap = cap

    def multiplier(self, open_requests, available_drivers):
        if available_drivers == 0:
            return self.cap
        return round(min(self.cap, max(1.0, open_requests / available_drivers)), 1)


@dataclass(frozen=True)
class Quote:
    vehicle: VehicleType
    surge: float

    def fare(self, km, minutes):
        r = RATES[self.vehicle]
        return round(max(r.minimum, (r.base + r.per_km * km + r.per_min * minutes) * self.surge), 2)


# ------------------------------------------------------------------- trip --
class TripStatus(Enum):
    REQUESTED = "requested"
    ASSIGNED = "assigned"
    ARRIVED = "arrived"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Trip:
    TRANSITIONS = {
        TripStatus.REQUESTED: {TripStatus.ASSIGNED, TripStatus.CANCELLED},
        TripStatus.ASSIGNED: {TripStatus.ARRIVED, TripStatus.CANCELLED},
        TripStatus.ARRIVED: {TripStatus.IN_PROGRESS, TripStatus.CANCELLED},
        TripStatus.IN_PROGRESS: {TripStatus.COMPLETED},
    }
    CANCEL_FEE_AFTER_ARRIVAL = 5.0

    _ids = itertools.count(1)

    def __init__(self, rider, pickup, dropoff, quote, clock):
        self.trip_id = next(self._ids)
        self.rider, self.pickup, self.dropoff, self.quote = rider, pickup, dropoff, quote
        self.clock = clock
        self.status = TripStatus.REQUESTED
        self.driver = None
        self.fare = None
        self.history = [(None, TripStatus.REQUESTED, clock())]
        self._started_at = None

    def _move(self, new):
        if new not in self.TRANSITIONS.get(self.status, ()):
            raise InvalidTransition(f"{self.status.name} -> {new.name}")
        self.history.append((self.status, new, self.clock()))
        self.status = new

    def assign(self, driver):
        self._move(TripStatus.ASSIGNED)
        self.driver = driver

    def arrive(self):
        self._move(TripStatus.ARRIVED)

    def start(self):
        self._move(TripStatus.IN_PROGRESS)
        self._started_at = self.clock()

    def complete(self):
        self._move(TripStatus.COMPLETED)
        minutes = (self.clock() - self._started_at) / 60
        self.fare = self.quote.fare(self.pickup.distance_to(self.dropoff), minutes)
        self.driver.free()
        return self.fare

    def cancel(self):
        fee = self.CANCEL_FEE_AFTER_ARRIVAL if self.status is TripStatus.ARRIVED else 0.0
        self._move(TripStatus.CANCELLED)
        if self.driver:
            self.driver.free()
        self.fare = fee
        return fee


# ----------------------------------------------------------------- facade --
class RideService:
    def __init__(self, index, matcher, surge, clock):
        self.index, self.matcher, self.surge, self.clock = index, matcher, surge, clock
        self.open_requests = 0

    def go_online(self, driver, loc):
        driver.status = DriverStatus.AVAILABLE
        self.index.update(driver, loc)

    def request(self, rider, pickup, dropoff, vehicle, accepts):
        """accepts(driver, trip) -> bool simulates the driver's tap on accept/decline."""
        candidates = [d for d in self.index.nearby(pickup, rings=2)
                      if d.vehicle is vehicle and d.status is DriverStatus.AVAILABLE]
        self.open_requests += 1
        quote = Quote(vehicle, self.surge.multiplier(self.open_requests, len(candidates)))
        trip = Trip(rider, pickup, dropoff, quote, self.clock)
        try:
            for driver in self.matcher.rank(pickup, candidates):
                if not driver.try_reserve():          # someone else got them
                    continue
                if accepts(driver, trip):
                    trip.assign(driver)
                    return trip
                driver.free()                         # declined: release
            trip.cancel()
            raise NoDriverAvailable(rider)
        finally:
            self.open_requests -= 1


if __name__ == "__main__":
    now = [0.0]
    clock = lambda: now[0]
    service = RideService(DriverIndex(1.0), BestRatedNearby(3.0), SurgePolicy(), clock)
    drivers = [Driver("d1", VehicleType.ECONOMY, Location(0, 0), 4.6),
               Driver("d2", VehicleType.ECONOMY, Location(0, 0), 4.9),
               Driver("d3", VehicleType.PREMIUM, Location(0, 0), 5.0)]
    for d, loc in zip(drivers, [Location(0.5, 0.5), Location(1.8, 1.2), Location(0.2, 0.1)]):
        service.go_online(d, loc)

    trip = service.request("rider-1", Location(0, 0), Location(6, 8), VehicleType.ECONOMY,
                           accepts=lambda d, t: d.driver_id != "d2")      # d2 declines
    print("assigned:", trip.driver.driver_id, "surge", trip.quote.surge)
    trip.arrive(); trip.start()
    now[0] += 20 * 60
    print("fare:", trip.complete())
    print("history:", [(a and a.name, b.name) for a, b, _ in trip.history])
    try:
        trip.cancel()
    except InvalidTransition as e:
        print("cannot cancel:", e)
