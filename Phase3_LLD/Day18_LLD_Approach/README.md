# Day 18: LLD Approach & Methodology

## Learning Objectives
By end of today you will:
- Have a step-by-step framework for any LLD problem
- Know how to identify entities, relationships, and behaviors
- Understand what makes a good LLD design
- Be ready to attack Days 19–25 confidently

---

## What is LLD?

**Low Level Design (LLD)** is about designing the classes, their attributes, methods, and relationships for a specific system.

It answers: *"Given this system requirement, what classes do I create and how do they interact?"*

LLD vs HLD:
| | LLD | HLD |
|--|-----|-----|
| Focus | Class structure, OOP design | Scalability, databases, services |
| Output | Class diagrams, code | Architecture diagrams |
| Key skills | OOP, design patterns | Distributed systems |

---

## The 5-Step LLD Framework

Use this for every problem:

### Step 1: Understand the Requirements

Read the problem. Ask:
- What entities exist in this system? (nouns = potential classes)
- What actions can they perform? (verbs = potential methods)
- What are the constraints?
- What are the edge cases?

### Step 2: Identify Entities → Classes

Convert nouns to classes. Ask for each: *Is this a class or just an attribute of another class?*

Example — Parking Lot:
- Parking Lot ✓ class
- Floor ✓ class  
- Parking Spot ✓ class
- Vehicle ✓ class
- Ticket ✓ class
- Payment ✓ class
- "Blue color" ✗ → attribute of Vehicle

### Step 3: Define Attributes and Relationships

For each class:
- **Attributes** — what data does it hold?
- **Relationships**:
  - "Has-a" (composition/aggregation): ParkingLot has-a list of Floors
  - "Is-a" (inheritance): Car is-a Vehicle
  - "Uses" (dependency): Ticket uses Vehicle

### Step 4: Define Methods (Behaviors)

For each class, what actions can it perform? What does it need to expose?

Keep methods small and focused (SRP). Think about:
- Constructor — what's required to create this object?
- Business logic methods
- State transitions
- Query methods

### Step 5: Apply Design Patterns

Review your design. Can any of these improve it?
- **Factory** — for creating different Vehicle types
- **Singleton** — for the ParkingLot or SystemManager
- **Observer** — for notifications (spot freed up)
- **Strategy** — for different pricing strategies
- **State** — for objects with multiple states (Ticket: ACTIVE, PAID, EXPIRED)

---

## What Interviewers Look For

| Criterion | Bad | Good |
|-----------|-----|------|
| Clarity | Vague classes | Clear, named, purposeful |
| Encapsulation | Public attributes everywhere | Private data + public interface |
| Extensibility | Hard to add new features | Easy to extend (OCP) |
| Relationships | Everything is inheritance | Mix of inheritance + composition |
| Enums/Constants | Magic strings "active", "paid" | Enums for states |
| Single Responsibility | God classes | Focused classes |

---

## Enums — Use Them for States

Always use enums for status/type values:

```python
from enum import Enum, auto

class SpotType(Enum):
    COMPACT   = "compact"
    REGULAR   = "regular"
    LARGE     = "large"
    HANDICAP  = "handicap"

class SpotStatus(Enum):
    AVAILABLE = auto()
    OCCUPIED  = auto()
    RESERVED  = auto()

class VehicleType(Enum):
    MOTORCYCLE = "motorcycle"
    CAR        = "car"
    TRUCK      = "truck"
```

Never use raw strings like `"available"` — they're typo-prone and not autocompleted.

---

## A Mini Example: Coffee Machine

Let's apply the framework to a simple coffee machine:

### Step 1 — Requirements
- Machine has ingredients (water, milk, coffee, sugar)
- User selects a drink type (espresso, latte, cappuccino)
- Machine checks if it can make the drink
- Makes the drink, reduces ingredients
- Admin can refill ingredients

### Step 2 — Entities
- `CoffeeMachine` — the main system
- `Ingredient` — water, milk, coffee, sugar with quantity
- `DrinkType` (Enum) — ESPRESSO, LATTE, CAPPUCCINO
- `Recipe` — maps drink type to required ingredients
- `Order` — a request to make a drink

### Step 3-5 — Implementation

```python
from enum import Enum
from dataclasses import dataclass
from typing import Dict


class DrinkType(Enum):
    ESPRESSO   = "espresso"
    LATTE      = "latte"
    CAPPUCCINO = "cappuccino"


@dataclass
class Ingredient:
    name:     str
    quantity: int   # in ml or grams

    def use(self, amount):
        if amount > self.quantity:
            raise ValueError(f"Not enough {self.name}: need {amount}, have {self.quantity}")
        self.quantity -= amount

    def refill(self, amount):
        self.quantity += amount


RECIPES: Dict[DrinkType, Dict[str, int]] = {
    DrinkType.ESPRESSO:   {"coffee": 20, "water": 50},
    DrinkType.LATTE:      {"coffee": 20, "water": 100, "milk": 150},
    DrinkType.CAPPUCCINO: {"coffee": 20, "water": 80,  "milk": 100},
}


class CoffeeMachine:
    def __init__(self):
        self._ingredients = {
            "water":  Ingredient("water", 1000),
            "milk":   Ingredient("milk", 500),
            "coffee": Ingredient("coffee", 200),
        }

    def can_make(self, drink: DrinkType) -> bool:
        recipe = RECIPES[drink]
        for ing, amount in recipe.items():
            if self._ingredients.get(ing, Ingredient(ing, 0)).quantity < amount:
                return False
        return True

    def make(self, drink: DrinkType):
        if not self.can_make(drink):
            raise ValueError(f"Cannot make {drink.value}: insufficient ingredients")
        recipe = RECIPES[drink]
        for ing, amount in recipe.items():
            self._ingredients[ing].use(amount)
        print(f"Making {drink.value}... Enjoy!")

    def refill(self, ingredient_name, amount):
        if ingredient_name in self._ingredients:
            self._ingredients[ingredient_name].refill(amount)
            print(f"Refilled {ingredient_name} by {amount}")
        else:
            print(f"Unknown ingredient: {ingredient_name}")

    def status(self):
        print("=== Machine Status ===")
        for name, ing in self._ingredients.items():
            print(f"  {name}: {ing.quantity}")


machine = CoffeeMachine()
machine.status()
machine.make(DrinkType.ESPRESSO)
machine.make(DrinkType.LATTE)
machine.status()
```

---

## Common Mistakes in LLD

1. **God class** — one class that does everything
2. **No enums** — using "active", "inactive" as raw strings
3. **Public attributes** — no encapsulation
4. **Overcomplicated** — don't add features not asked for
5. **Forgetting edge cases** — full parking lot, empty cart, negative price

---

## Template for Each LLD Problem

For Days 19–25, you'll follow this pattern:

```
Problem Statement
    ↓
Requirements Breakdown
    ↓
Entities → Classes
    ↓
Relationships
    ↓
Core Methods
    ↓
Design Patterns used
    ↓
Complete Implementation
    ↓
Test Scenarios
```

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase3_LLD/Day18_LLD_Approach
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 19: Parking Lot System** — Your first complete LLD. We'll design and code a full parking lot system from scratch applying everything you've learned.
