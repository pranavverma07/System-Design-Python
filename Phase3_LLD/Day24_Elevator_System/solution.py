"""
Day 24: Elevator System — Complete Solution
============================================
Patterns used: Singleton, Strategy (scheduler), State (elevator), Observer
Run this file directly to see the demo.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Optional


# =============================================================================
# Enums
# =============================================================================

class Direction(Enum):
    UP   = "UP"
    DOWN = "DOWN"
    IDLE = "IDLE"


class ElevatorStatus(Enum):
    IDLE        = auto()
    MOVING_UP   = auto()
    MOVING_DOWN = auto()
    DOORS_OPEN  = auto()
    MAINTENANCE = auto()


class DoorStatus(Enum):
    OPEN   = auto()
    CLOSED = auto()


# =============================================================================
# Data classes
# =============================================================================

@dataclass
class HallCall:
    floor:     int
    direction: Direction

    def __repr__(self):
        return f"HallCall(floor={self.floor}, dir={self.direction.value})"


# =============================================================================
# Observer
# =============================================================================

class ElevatorObserver(ABC):
    @abstractmethod
    def on_floor_arrival(self, elevator: "Elevator", floor: int) -> None:
        pass

    @abstractmethod
    def on_door_event(self, elevator: "Elevator", event: str) -> None:
        pass


class ConsoleLogger(ElevatorObserver):
    def on_floor_arrival(self, elevator: "Elevator", floor: int) -> None:
        print(f"  [E{elevator.elevator_id}] Arrived at floor {floor}")

    def on_door_event(self, elevator: "Elevator", event: str) -> None:
        print(f"  [E{elevator.elevator_id}] Door {event}")


# =============================================================================
# Door
# =============================================================================

class ElevatorDoor:
    def __init__(self, elevator_id: int):
        self._elevator_id = elevator_id
        self._status      = DoorStatus.CLOSED

    @property
    def status(self) -> DoorStatus:
        return self._status

    @property
    def is_open(self) -> bool:
        return self._status == DoorStatus.OPEN

    def open(self) -> None:
        if self._status != DoorStatus.OPEN:
            self._status = DoorStatus.OPEN

    def close(self) -> None:
        if self._status != DoorStatus.CLOSED:
            self._status = DoorStatus.CLOSED


# =============================================================================
# Elevator
# =============================================================================

class Elevator:
    def __init__(self, elevator_id: int, total_floors: int,
                 start_floor: int = 1, capacity: int = 10):
        self._elevator_id   = elevator_id
        self._total_floors  = total_floors
        self._current_floor = start_floor
        self._capacity      = capacity
        self._passengers    = 0
        self._status        = ElevatorStatus.IDLE
        self._direction     = Direction.IDLE
        self._destinations: set[int] = set()
        self._door          = ElevatorDoor(elevator_id)
        self._observers:    list[ElevatorObserver] = []

    @property
    def elevator_id(self) -> int:
        return self._elevator_id

    @property
    def current_floor(self) -> int:
        return self._current_floor

    @property
    def status(self) -> ElevatorStatus:
        return self._status

    @property
    def direction(self) -> Direction:
        return self._direction

    @property
    def destinations(self) -> set[int]:
        return frozenset(self._destinations)

    def add_observer(self, observer: ElevatorObserver) -> None:
        self._observers.append(observer)

    def add_destination(self, floor: int) -> None:
        if floor < 1 or floor > self._total_floors:
            raise ValueError(f"Floor {floor} out of range (1-{self._total_floors})")
        if floor == self._current_floor and self._status == ElevatorStatus.DOORS_OPEN:
            return  # already here with door open
        self._destinations.add(floor)
        self._update_direction()

    def open_door(self) -> None:
        if self._status == ElevatorStatus.MAINTENANCE:
            return
        self._door.open()
        self._status = ElevatorStatus.DOORS_OPEN
        for obs in self._observers:
            obs.on_door_event(self, "OPENED")

    def close_door(self) -> None:
        self._door.close()
        for obs in self._observers:
            obs.on_door_event(self, "CLOSED")
        if self._destinations:
            self._update_direction()
        else:
            self._status    = ElevatorStatus.IDLE
            self._direction = Direction.IDLE

    def move_one_floor(self) -> bool:
        """Move one floor toward next stop. Returns True if moved."""
        if self._status == ElevatorStatus.MAINTENANCE:
            return False
        if self._status == ElevatorStatus.DOORS_OPEN:
            return False

        next_stop = self.next_stop()
        if next_stop is None:
            self._status    = ElevatorStatus.IDLE
            self._direction = Direction.IDLE
            return False

        if next_stop > self._current_floor:
            self._current_floor += 1
            self._status    = ElevatorStatus.MOVING_UP
            self._direction = Direction.UP
        elif next_stop < self._current_floor:
            self._current_floor -= 1
            self._status    = ElevatorStatus.MOVING_DOWN
            self._direction = Direction.DOWN

        # Arrived at a destination?
        if self._current_floor in self._destinations:
            self._destinations.discard(self._current_floor)
            for obs in self._observers:
                obs.on_floor_arrival(self, self._current_floor)
            self.open_door()

        return True

    def next_stop(self) -> Optional[int]:
        """SCAN: serve destinations in current direction first."""
        if not self._destinations:
            return None

        if self._direction == Direction.UP:
            above = [f for f in self._destinations if f >= self._current_floor]
            if above:
                return min(above)
            # No more above → reverse
            return max([f for f in self._destinations if f < self._current_floor],
                       default=None)

        if self._direction == Direction.DOWN:
            below = [f for f in self._destinations if f <= self._current_floor]
            if below:
                return max(below)
            return min([f for f in self._destinations if f > self._current_floor],
                       default=None)

        # IDLE — go to nearest
        return min(self._destinations, key=lambda f: abs(f - self._current_floor))

    def emergency_stop(self) -> None:
        self._destinations.clear()
        self._status    = ElevatorStatus.MAINTENANCE
        self._direction = Direction.IDLE
        print(f"  [E{self._elevator_id}] EMERGENCY STOP at floor {self._current_floor}")

    def is_idle(self) -> bool:
        return self._status == ElevatorStatus.IDLE and not self._destinations

    def distance_to(self, floor: int) -> int:
        return abs(self._current_floor - floor)

    def _update_direction(self) -> None:
        if not self._destinations:
            self._direction = Direction.IDLE
            self._status    = ElevatorStatus.IDLE
            return

        next_s = self.next_stop()
        if next_s is None:
            return

        if self._status not in (ElevatorStatus.MOVING_UP,
                                 ElevatorStatus.MOVING_DOWN):
            if next_s > self._current_floor:
                self._direction = Direction.UP
                self._status    = ElevatorStatus.MOVING_UP
            elif next_s < self._current_floor:
                self._direction = Direction.DOWN
                self._status    = ElevatorStatus.MOVING_DOWN

    def __repr__(self):
        dests = sorted(self._destinations)
        return (f"Elevator({self._elevator_id} | "
                f"Floor {self._current_floor} | "
                f"{self._status.name} {self._direction.value} | "
                f"→{dests})")


# =============================================================================
# Scheduler (Strategy)
# =============================================================================

class Scheduler(ABC):
    @abstractmethod
    def assign(self, elevators: list[Elevator],
               call: HallCall) -> Optional[Elevator]:
        pass


class NearestIdleScheduler(Scheduler):
    """Assign the idle elevator closest to the requested floor."""
    def assign(self, elevators: list[Elevator],
               call: HallCall) -> Optional[Elevator]:
        candidates = [e for e in elevators if e.is_idle()
                      and e.status != ElevatorStatus.MAINTENANCE]
        if not candidates:
            return None
        return min(candidates, key=lambda e: e.distance_to(call.floor))


class NearestAnyScheduler(Scheduler):
    """Assign nearest elevator (idle or traveling same direction)."""
    def assign(self, elevators: list[Elevator],
               call: HallCall) -> Optional[Elevator]:
        available = [e for e in elevators
                     if e.status != ElevatorStatus.MAINTENANCE]
        if not available:
            return None

        def score(e: Elevator) -> int:
            if e.is_idle():
                return e.distance_to(call.floor)
            if (call.direction == Direction.UP and
                    e.direction == Direction.UP and
                    e.current_floor <= call.floor):
                return e.distance_to(call.floor)
            if (call.direction == Direction.DOWN and
                    e.direction == Direction.DOWN and
                    e.current_floor >= call.floor):
                return e.distance_to(call.floor)
            return 100 + e.distance_to(call.floor)  # penalty for wrong direction

        return min(available, key=score)


# =============================================================================
# ElevatorSystem (Singleton)
# =============================================================================

class ElevatorSystem:
    _instance: Optional["ElevatorSystem"] = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, total_floors: int = 10,
                 num_elevators: int = 3,
                 scheduler: Optional[Scheduler] = None):
        if hasattr(self, "_initialized"):
            return
        self._total_floors     = total_floors
        self._scheduler        = scheduler or NearestAnyScheduler()
        self._pending_calls:   list[HallCall] = []
        self._tick             = 0
        logger                 = ConsoleLogger()
        self._elevators        = [
            Elevator(i + 1, total_floors, start_floor=1)
            for i in range(num_elevators)
        ]
        for e in self._elevators:
            e.add_observer(logger)
        self._initialized = True

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    @property
    def elevators(self) -> list[Elevator]:
        return list(self._elevators)

    # ── Hall call (outside elevator) ────────────────────────────────────────
    def request_elevator(self, floor: int,
                         direction: Direction = Direction.UP) -> Optional[Elevator]:
        if not (1 <= floor <= self._total_floors):
            raise ValueError(f"Floor {floor} out of range")
        call     = HallCall(floor, direction)
        assigned = self._scheduler.assign(self._elevators, call)
        if assigned:
            print(f"[SYSTEM] Hall call floor {floor} {direction.value} "
                  f"→ Elevator {assigned.elevator_id}")
            assigned.add_destination(floor)
        else:
            print(f"[SYSTEM] No elevator available — queuing {call}")
            self._pending_calls.append(call)
        return assigned

    # ── Car call (inside elevator) ───────────────────────────────────────────
    def select_floor(self, elevator_id: int, floor: int) -> None:
        elevator = self._get_elevator(elevator_id)
        elevator.add_destination(floor)
        print(f"[SYSTEM] E{elevator_id} car call → floor {floor}")

    # ── Simulation tick ─────────────────────────────────────────────────────
    def step(self) -> None:
        self._tick += 1
        print(f"\n--- Tick {self._tick} ---")

        for elevator in self._elevators:
            if elevator.status == ElevatorStatus.DOORS_OPEN:
                elevator.close_door()
            else:
                elevator.move_one_floor()

        # Re-attempt pending calls
        still_pending = []
        for call in self._pending_calls:
            assigned = self._scheduler.assign(self._elevators, call)
            if assigned:
                print(f"[SYSTEM] Pending {call} → Elevator {assigned.elevator_id}")
                assigned.add_destination(call.floor)
            else:
                still_pending.append(call)
        self._pending_calls = still_pending

    def run(self, ticks: int) -> None:
        for _ in range(ticks):
            self.step()
            self.status()
            if all(e.is_idle() or e.status == ElevatorStatus.MAINTENANCE
                   for e in self._elevators) and not self._pending_calls:
                print("[SYSTEM] All requests served.")
                break

    # ── Emergency ───────────────────────────────────────────────────────────
    def emergency_stop_all(self) -> None:
        print("[SYSTEM] EMERGENCY STOP ALL ELEVATORS")
        for e in self._elevators:
            e.emergency_stop()

    # ── Status ──────────────────────────────────────────────────────────────
    def status(self) -> None:
        print(f"\n  Building: {self._total_floors} floors | "
              f"Tick: {self._tick}")
        for e in self._elevators:
            print(f"  {e}")
        if self._pending_calls:
            print(f"  Pending: {self._pending_calls}")

    # ── Helper ──────────────────────────────────────────────────────────────
    def _get_elevator(self, elevator_id: int) -> Elevator:
        for e in self._elevators:
            if e.elevator_id == elevator_id:
                return e
        raise ValueError(f"Elevator {elevator_id} not found")


# =============================================================================
# Demo
# =============================================================================

if __name__ == "__main__":
    print("=" * 55)
    print("  ELEVATOR SYSTEM DEMO")
    print("=" * 55)

    ElevatorSystem.reset()
    system = ElevatorSystem(total_floors=10, num_elevators=3)

    system.status()

    # ── Scenario 1: Multiple hall calls ─────────────────────────────────────
    print("\n--- Scenario 1: Hall calls from different floors ---")
    system.request_elevator(5, Direction.UP)    # → nearest elevator
    system.request_elevator(8, Direction.DOWN)
    system.request_elevator(3, Direction.UP)

    # Simulate
    system.run(ticks=12)

    # ── Scenario 2: Car calls (inside elevator) ──────────────────────────────
    print("\n--- Scenario 2: Car calls added mid-trip ---")
    ElevatorSystem.reset()
    sys2 = ElevatorSystem(total_floors=10, num_elevators=2)

    sys2.request_elevator(1, Direction.UP)   # E1 gets called to floor 1 (already there)
    sys2.select_floor(1, 7)                  # Passenger inside E1 presses 7
    sys2.select_floor(1, 4)                  # Also presses 4 (SCAN: serve 4 → 7)
    sys2.request_elevator(6, Direction.UP)   # E2 handles this

    sys2.run(ticks=12)

    # ── Scenario 3: Emergency stop ───────────────────────────────────────────
    print("\n--- Scenario 3: Emergency stop ---")
    ElevatorSystem.reset()
    sys3 = ElevatorSystem(total_floors=15, num_elevators=2)
    sys3.request_elevator(12, Direction.DOWN)
    sys3.request_elevator(7,  Direction.UP)
    sys3.step()
    sys3.step()
    sys3.emergency_stop_all()
    sys3.status()

    print("\nAll scenarios completed.")
