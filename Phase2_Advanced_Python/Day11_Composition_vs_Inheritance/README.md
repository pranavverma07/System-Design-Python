# Day 11: Composition vs Inheritance

## Learning Objectives
By end of today you will:
- Understand the fundamental difference between "is-a" and "has-a"
- Know when inheritance is right and when composition is better
- Implement composition by injecting objects into other objects
- Understand why "Favor composition over inheritance" is a classic design rule

---

## The Two Core Relationships

| Relationship | Question | Python | Example |
|-------------|---------|--------|---------|
| **Inheritance** | "Is-a" | `class Dog(Animal)` | Dog IS-A Animal |
| **Composition** | "Has-a" | `self.engine = Engine()` | Car HAS-A Engine |

The rule: **Use inheritance only when you genuinely have an "is-a" relationship.**

---

## The Problem with Overusing Inheritance

Say you model a car system. You start with:

```
Vehicle
  └── Car
       └── ElectricCar
            └── ElectricCarWithAutopilot
```

Then you need a `GasCar`, `HybridCar`, `ElectricTruck`, `GasTruck`... The hierarchy explodes. Every combination needs its own class.

The problem: inheritance bakes in one axis of variation (electric/gas) into the structure. What if you also want to vary: autopilot, manual, sport mode, luxury mode?

**Composition solves this** by making features independent components you can mix.

---

## Composition Example

```python
# --- Components (independent, reusable) ---

class GasEngine:
    def start(self):
        return "Gas engine roars to life"

    def fuel_type(self):
        return "Gasoline"


class ElectricEngine:
    def start(self):
        return "Electric motor hums silently"

    def fuel_type(self):
        return "Electric"


class ManualTransmission:
    def shift(self, gear):
        return f"Manually shifted to gear {gear}"


class AutomaticTransmission:
    def shift(self, gear):
        return f"Auto-shifted to gear {gear}"


class BasicAudio:
    def play(self, song):
        return f"Playing: {song}"


class PremiumAudio:
    def play(self, song):
        return f"[Surround Sound] {song}"


# --- The composed Car ---

class Car:
    def __init__(self, brand, engine, transmission, audio):
        self.brand        = brand
        self._engine      = engine           # HAS-A Engine
        self._transmission = transmission    # HAS-A Transmission
        self._audio       = audio            # HAS-A Audio system

    def start(self):
        print(f"{self.brand}: {self._engine.start()}")

    def shift(self, gear):
        print(f"{self.brand}: {self._transmission.shift(gear)}")

    def play_music(self, song):
        print(f"{self.brand}: {self._audio.play(song)}")

    def describe(self):
        print(f"{self.brand} | Fuel: {self._engine.fuel_type()}")


# Mix and match ANY combination
tesla   = Car("Tesla", ElectricEngine(), AutomaticTransmission(), PremiumAudio())
mustang = Car("Mustang", GasEngine(), ManualTransmission(), BasicAudio())
prius   = Car("Prius", ElectricEngine(), AutomaticTransmission(), BasicAudio())

tesla.start()
tesla.play_music("Bohemian Rhapsody")
mustang.start()
mustang.shift(3)
prius.describe()
```

Adding a `HybridEngine` requires writing only `HybridEngine` — no changes to `Car`.

---

## The Classic Example: Duck

Common beginner mistake with inheritance:

```python
# Wrong: Using inheritance just to reuse fly() and swim()
class FlyingAnimal:
    def fly(self): print("Flying!")

class SwimmingAnimal:
    def swim(self): print("Swimming!")

class Duck(FlyingAnimal, SwimmingAnimal):
    pass

# Problem: what about a Penguin? It swims but doesn't fly.
# What about a FlyingFish? What about a Bat?
# You end up with confusing multiple inheritance.
```

**Better with composition:**

```python
class FlyBehavior:
    def fly(self):
        print("Flying through the air!")

class NoFlyBehavior:
    def fly(self):
        print("Can't fly!")

class SwimBehavior:
    def swim(self):
        print("Swimming!")

class NoSwimBehavior:
    def swim(self):
        print("Can't swim!")

class Duck:
    def __init__(self):
        self._fly_behavior  = FlyBehavior()
        self._swim_behavior = SwimBehavior()

    def fly(self):
        self._fly_behavior.fly()

    def swim(self):
        self._swim_behavior.swim()

class Penguin:
    def __init__(self):
        self._fly_behavior  = NoFlyBehavior()
        self._swim_behavior = SwimBehavior()

    def fly(self):
        self._fly_behavior.fly()

    def swim(self):
        self._swim_behavior.swim()

duck    = Duck()
penguin = Penguin()

duck.fly()      # Flying through the air!
penguin.fly()   # Can't fly!
duck.swim()     # Swimming!
penguin.swim()  # Swimming!
```

You can even **change behavior at runtime**:
```python
duck._fly_behavior = NoFlyBehavior()   # duck got injured
duck.fly()    # Can't fly!
```

Inheritance cannot do this.

---

## Real System Design Example: Logger

```python
class ConsoleOutput:
    def write(self, message):
        print(f"CONSOLE: {message}")

class FileOutput:
    def __init__(self, filename):
        self.filename = filename
        self._buffer  = []

    def write(self, message):
        self._buffer.append(message)
        print(f"FILE({self.filename}): {message}")

class JSONFormatter:
    def format(self, level, message):
        return f'{{"level": "{level}", "msg": "{message}"}}'

class PlainFormatter:
    def format(self, level, message):
        return f"[{level}] {message}"


class Logger:
    def __init__(self, name, output, formatter):
        self.name       = name
        self._output    = output      # HAS-A Output strategy
        self._formatter = formatter   # HAS-A Formatter strategy

    def log(self, level, message):
        formatted = self._formatter.format(level, message)
        self._output.write(f"{self.name}: {formatted}")

    def info(self, msg):
        self.log("INFO", msg)

    def error(self, msg):
        self.log("ERROR", msg)


# Any combination of output + formatter
console_json = Logger("App", ConsoleOutput(), JSONFormatter())
file_plain   = Logger("DB",  FileOutput("db.log"), PlainFormatter())

console_json.info("Server started")
console_json.error("Connection refused")
file_plain.info("Query executed")
```

---

## Decision Framework

```
Question: Should I use inheritance or composition?

Step 1: Is the relationship genuinely "is-a"?
    NO  → Use composition
    YES → Continue to step 2

Step 2: Will the parent class change? Will subclasses need different behavior?
    YES → Consider composition (more flexible)
    NO  → Inheritance is probably fine

Step 3: Do I need to change behavior at runtime?
    YES → Must use composition (inheritance is fixed at creation)
    NO  → Either works
```

**Practical guideline:** Limit inheritance to 2 levels deep maximum. Beyond that, composition almost always leads to simpler, more flexible code.

---

## Key Takeaways

1. **Inheritance = "is-a"** — Dog IS-A Animal
2. **Composition = "has-a"** — Car HAS-A Engine
3. Prefer composition when:
   - You want to vary behavior independently
   - You need runtime behavior changes
   - Inheritance hierarchies are getting deep/complex
4. "Favor composition over inheritance" — Gang of Four (Design Patterns book)
5. Composition leads to more testable code (inject mock components)

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase2_Advanced_Python/Day11_Composition_vs_Inheritance
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 12: SOLID Principles** — The 5 guiding rules of good OOP design, explained with real examples. These are the foundation for everything in system design interviews.
