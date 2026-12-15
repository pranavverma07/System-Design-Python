# Day 13: Creational Design Patterns

## Learning Objectives
By end of today you will:
- Understand what design patterns are
- Implement Singleton, Factory Method, and Builder patterns
- Know when each pattern applies in system design
- See these patterns in Python's own standard library

---

## What are Design Patterns?

Design patterns are **proven, named solutions to recurring design problems**. They're not code you copy — they're blueprints.

Creational patterns govern **how objects are created**.

---

## 1. Singleton Pattern

**Intent:** Ensure a class has only ONE instance, and provide global access to it.

**When to use:** Config manager, database connection pool, logger, cache manager.

```python
class DatabaseConnection:
    _instance = None   # class variable holding the single instance

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            print("Creating new DatabaseConnection instance")
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, host="localhost", port=5432):
        if not hasattr(self, "_initialized"):
            self.host = host
            self.port = port
            self._initialized = True
            print(f"Connected to {self.host}:{self.port}")

    def query(self, sql):
        print(f"[{self.host}:{self.port}] Executing: {sql}")


# Always returns the same instance
db1 = DatabaseConnection("prod-db.example.com", 5432)
db2 = DatabaseConnection("other-host", 1234)   # init is ignored for 2nd call

print(db1 is db2)     # True — same object!
print(db1.host)       # prod-db.example.com
print(db2.host)       # prod-db.example.com — same!

db1.query("SELECT * FROM users")
db2.query("SELECT * FROM orders")
```

**Thread-safe Singleton (important for real systems):**
```python
import threading

class ThreadSafeSingleton:
    _instance = None
    _lock     = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
        return cls._instance
```

---

## 2. Factory Method Pattern

**Intent:** Define an interface for creating objects, but let subclasses (or a factory class) decide which class to instantiate.

**When to use:** When you need to create objects but don't know the exact type at compile time. Common in plugin systems, payment gateways, notification systems.

### Simple Factory Function

```python
class Dog:
    def __init__(self, name):
        self.name = name
    def speak(self):
        return f"{self.name}: Woof!"

class Cat:
    def __init__(self, name):
        self.name = name
    def speak(self):
        return f"{self.name}: Meow!"

class Duck:
    def __init__(self, name):
        self.name = name
    def speak(self):
        return f"{self.name}: Quack!"


def animal_factory(animal_type, name):
    """Simple factory function."""
    animals = {
        "dog":  Dog,
        "cat":  Cat,
        "duck": Duck,
    }
    if animal_type not in animals:
        raise ValueError(f"Unknown animal type: {animal_type}")
    return animals[animal_type](name)


pets = [
    animal_factory("dog", "Rex"),
    animal_factory("cat", "Luna"),
    animal_factory("duck", "Donald"),
]

for pet in pets:
    print(pet.speak())
```

### Factory Method (OOP Style)

```python
from abc import ABC, abstractmethod


class Notification(ABC):
    @abstractmethod
    def send(self, recipient, message): pass


class EmailNotification(Notification):
    def send(self, recipient, message):
        print(f"Email → {recipient}: {message}")


class SMSNotification(Notification):
    def send(self, recipient, message):
        print(f"SMS → {recipient}: {message[:160]}")


class PushNotification(Notification):
    def send(self, recipient, message):
        print(f"Push → Device {recipient}: {message[:50]}")


class NotificationFactory:
    """Central factory for creating notifications."""

    _registry = {
        "email": EmailNotification,
        "sms":   SMSNotification,
        "push":  PushNotification,
    }

    @classmethod
    def create(cls, channel: str) -> Notification:
        if channel not in cls._registry:
            raise ValueError(f"Unknown channel: {channel}")
        return cls._registry[channel]()

    @classmethod
    def register(cls, channel, notification_class):
        """Extensible! Register new channels without modifying factory."""
        cls._registry[channel] = notification_class


factory = NotificationFactory()
for channel in ["email", "sms", "push"]:
    notif = NotificationFactory.create(channel)
    notif.send("Alice", "Your order has shipped!")
```

---

## 3. Builder Pattern

**Intent:** Construct complex objects step by step. Separate the construction from the representation.

**When to use:** When an object has many optional parameters, or when construction involves multiple steps. Common for: HTTP requests, database queries, UI components.

```python
class Pizza:
    """The complex object being built."""
    def __init__(self):
        self.size       = None
        self.crust      = None
        self.sauce      = None
        self.cheese     = None
        self.toppings   = []

    def __str__(self):
        toppings = ", ".join(self.toppings) if self.toppings else "none"
        return (f"Pizza: {self.size} | {self.crust} crust | "
                f"{self.sauce} sauce | {self.cheese} cheese | "
                f"Toppings: {toppings}")


class PizzaBuilder:
    """Builds a Pizza step by step."""

    def __init__(self):
        self._pizza = Pizza()

    def size(self, size):
        self._pizza.size = size
        return self   # return self for method chaining

    def crust(self, crust_type):
        self._pizza.crust = crust_type
        return self

    def sauce(self, sauce_type):
        self._pizza.sauce = sauce_type
        return self

    def cheese(self, cheese_type):
        self._pizza.cheese = cheese_type
        return self

    def topping(self, topping):
        self._pizza.toppings.append(topping)
        return self

    def build(self) -> Pizza:
        if not all([self._pizza.size, self._pizza.crust, self._pizza.sauce]):
            raise ValueError("Size, crust, and sauce are required")
        result = self._pizza
        self._pizza = Pizza()   # reset for next build
        return result


# Method chaining makes it readable
margherita = (PizzaBuilder()
    .size("Large")
    .crust("Thin")
    .sauce("Tomato")
    .cheese("Mozzarella")
    .topping("Basil")
    .build())

meat_feast = (PizzaBuilder()
    .size("XL")
    .crust("Thick")
    .sauce("BBQ")
    .cheese("Cheddar")
    .topping("Pepperoni")
    .topping("Sausage")
    .topping("Bacon")
    .build())

print(margherita)
print(meat_feast)
```

### Builder with Director

A **Director** defines preset build sequences:

```python
class PizzaDirector:
    def __init__(self, builder: PizzaBuilder):
        self._builder = builder

    def make_margherita(self):
        return (self._builder
            .size("Medium")
            .crust("Thin")
            .sauce("Tomato")
            .cheese("Mozzarella")
            .topping("Basil")
            .build())

    def make_bbq_chicken(self):
        return (self._builder
            .size("Large")
            .crust("Thick")
            .sauce("BBQ")
            .cheese("Cheddar")
            .topping("Chicken")
            .topping("Red Onion")
            .build())


director = PizzaDirector(PizzaBuilder())
print(director.make_margherita())
print(director.make_bbq_chicken())
```

---

## Pattern Comparison

| Pattern | Problem Solved | Key Feature |
|---------|--------------|-------------|
| Singleton | Multiple instances cause bugs | Guarantees one instance |
| Factory | Creating objects of unknown type | Centralizes object creation logic |
| Builder | Constructor with 10+ params is unreadable | Step-by-step construction + chaining |

---

## These Patterns in Python's Standard Library

- **Singleton**: `logging.getLogger("name")` — same logger name = same instance
- **Factory**: `datetime.fromisoformat("2024-01-01")` — factory method
- **Builder**: `urllib.parse.urlencode(params)` — building URLs step-by-step

---

## Key Takeaways

1. **Singleton** — one instance only; use `__new__` + class variable; add thread lock for production
2. **Factory** — centralizes creation; maps type strings to classes; use a registry dict for extensibility
3. **Builder** — step-by-step construction with method chaining; `build()` validates and returns the object

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase2_Advanced_Python/Day13_Creational_Patterns
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 14: Structural Patterns** — Adapter, Decorator, and Facade — patterns for composing classes and objects into larger structures.
