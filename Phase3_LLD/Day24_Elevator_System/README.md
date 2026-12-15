# Day 24: Elevator System — LLD

## Problem Statement

Design an Elevator System for a building with:
- Multiple elevators
- Passengers requesting elevators from floors (hall calls)
- Passengers selecting destination floors inside elevators (car calls)
- Optimal elevator assignment (nearest available)
- Door open/close, moving up/down states

---

## Step 1 — Requirements Breakdown

**Functional Requirements:**
- Floors can request an elevator (press UP or DOWN button)
- Assigned elevator moves to the floor and picks up passengers
- Passengers select a destination floor inside
- Elevator serves all pending requests efficiently
- Emergency stop button

**Constraints:**
- One elevator at a time is assigned to a hall call
- Elevator serves car calls in order while traveling (SCAN algorithm)
- Elevator has a max capacity (weight / passengers)

---

## Step 2 — Entities → Classes

| Noun | Class or Attribute? |
|------|-------------------|
| ElevatorSystem | ✓ Class (Singleton) |
| Elevator | ✓ Class |
| ElevatorDoor | ✓ Class |
| Request | ✓ dataclass |
| Direction | Enum (UP, DOWN, IDLE) |
| ElevatorStatus | Enum (IDLE, MOVING_UP, MOVING_DOWN, DOORS_OPEN, MAINTENANCE) |
| HallCall | ✓ dataclass (floor + direction) |
| Scheduler | ✓ Class (Strategy for assignment) |

---

## Step 3 — Relationships

```
ElevatorSystem (Singleton)
  ├── elevators: list[Elevator]
  ├── scheduler: Scheduler
  └── pending_hall_calls: list[HallCall]

Elevator
  ├── current_floor: int
  ├── direction: Direction
  ├── status: ElevatorStatus
  ├── door: ElevatorDoor
  └── destinations: set[int]  (car calls)

ElevatorDoor
  └── status: DoorStatus (OPEN, CLOSED)

HallCall (dataclass)
  ├── floor: int
  └── direction: Direction

Scheduler (abstract)
  └── assign(elevators, hall_call) → Elevator
```

---

## Step 4 — Core Methods

```
ElevatorSystem:
  request_elevator(floor, direction) → Elevator
  step()                             → None (advance simulation by 1 tick)
  emergency_stop()                   → None

Elevator:
  add_destination(floor)             → None
  open_door()                        → None
  close_door()                       → None
  move()                             → None  (one step toward next target)
  next_stop()                        → int | None

Scheduler:
  assign(elevators, call)            → Elevator | None
```

---

## Step 5 — Design Patterns Used

| Pattern | Where | Why |
|---------|-------|-----|
| **Singleton** | ElevatorSystem | One controller per building |
| **Strategy** | Scheduler | Swap NEAREST_CAR vs SCAN algorithms |
| **State** | ElevatorStatus | Clear rules for each operational state |
| **Observer** | ElevatorObserver | Log/notify on floor arrivals |

---

## SCAN Algorithm (Elevator Movement)

The SCAN algorithm (also called "elevator algorithm") works like this:

```
- Elevator moves in one direction until no more requests in that direction
- Then reverses and serves requests in the other direction
- Efficient: avoids starvation, minimizes total travel distance

Example:
  Elevator at floor 3, going UP
  Destinations: {5, 7, 2, 1}
  
  Serve going UP: 5 → 7
  Reverse to DOWN: 2 → 1
```

---

## Complete Implementation

See `solution.py` for the full runnable code.

### Key State Transitions

```
IDLE ──────────────────────────────► MOVING_UP / MOVING_DOWN
     (destination added)

MOVING_UP/DOWN ────────────────────► DOORS_OPEN
               (arrives at floor)

DOORS_OPEN ────────────────────────► MOVING_UP/DOWN or IDLE
           (door closes)

Any state ─────────────────────────► MAINTENANCE
          (emergency stop)
```

---

## Test Scenarios

| Scenario | Expected |
|----------|----------|
| Single elevator, one request | Elevator moves to floor, serves request |
| Multiple requests same direction | SCAN serves all going up, then down |
| Nearest elevator assigned | Closest idle elevator gets the call |
| All elevators busy | Hall call queued until one is available |
| Emergency stop | All elevators halt immediately |
| Car call while moving | Added to destination set, served in order |

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase3_LLD/Day24_Elevator_System
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up

**Day 25: LLD Review & Interview Prep** — Patterns recap, common interview questions, how to walk through an LLD problem in 30 minutes, and a timed practice session.
