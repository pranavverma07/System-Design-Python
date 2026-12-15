# Day 8: Abstract Classes & Interfaces

## Learning Objectives
By end of today you will:
- Understand what an abstract class is and why it exists
- Use Python's `ABC` (Abstract Base Class) module
- Define methods that subclasses MUST implement using `@abstractmethod`
- Know the difference between an abstract class and a concrete class
- Understand how abstract classes enforce contracts in system design

---

## The Problem: Forgotten Method Implementations

From Day 7, our `Animal.speak()` raised `NotImplementedError`:

```python
class Animal:
    def speak(self):
        raise NotImplementedError("Subclasses must implement speak()")

class Dog(Animal):
    def speak(self):
        return "Woof!"

class NewAnimal(Animal):
    pass   # forgot to implement speak()!

a = NewAnimal()
a.speak()   # Runtime error — discovered only when called!
```

The bug isn't caught until the method is actually called, potentially deep in production code.

**Abstract classes catch this at instantiation time.**

---

## Abstract Base Classes (ABC)

```python
from abc import ABC, abstractmethod

class Animal(ABC):   # inherit from ABC

    @abstractmethod
    def speak(self):   # must be implemented by subclasses
        pass

    @abstractmethod
    def move(self):
        pass

    def breathe(self):   # concrete method — not abstract, inherited as-is
        print(f"{self.name} is breathing")
```

Now Python **prevents instantiation** of incomplete classes:

```python
# Can't create Animal directly
a = Animal()     # TypeError: Can't instantiate abstract class Animal
                 # with abstract methods: move, speak

class Dog(Animal):
    def speak(self):
        return "Woof!"
    # forgot move()!

d = Dog()        # TypeError: Can't instantiate abstract class Dog
                 # with abstract method: move

class Dog(Animal):
    def speak(self):
        return "Woof!"
    def move(self):
        print("Running on 4 legs")

d = Dog()   # Works! Dog implements all abstract methods
d.breathe() # Uses Animal's concrete method
```

---

## Full Example: Shape Interface

```python
from abc import ABC, abstractmethod
import math


class Shape(ABC):
    """Abstract base for all shapes. Every shape MUST have area, perimeter, describe."""

    def __init__(self, color="white"):
        self.color = color

    @abstractmethod
    def area(self) -> float:
        pass

    @abstractmethod
    def perimeter(self) -> float:
        pass

    def describe(self):   # concrete — shared by all shapes
        print(f"{type(self).__name__} | Color: {self.color} "
              f"| Area: {self.area():.2f} | Perimeter: {self.perimeter():.2f}")


class Circle(Shape):
    def __init__(self, radius, color="white"):
        super().__init__(color)
        self.radius = radius

    def area(self):
        return math.pi * self.radius ** 2

    def perimeter(self):
        return 2 * math.pi * self.radius


class Rectangle(Shape):
    def __init__(self, width, height, color="white"):
        super().__init__(color)
        self.width  = width
        self.height = height

    def area(self):
        return self.width * self.height

    def perimeter(self):
        return 2 * (self.width + self.height)


class Triangle(Shape):
    def __init__(self, a, b, c, color="white"):
        super().__init__(color)
        self.a, self.b, self.c = a, b, c

    def area(self):
        s = (self.a + self.b + self.c) / 2
        return math.sqrt(s * (s - self.a) * (s - self.b) * (s - self.c))

    def perimeter(self):
        return self.a + self.b + self.c


shapes: list[Shape] = [
    Circle(7, "red"),
    Rectangle(5, 3, "blue"),
    Triangle(3, 4, 5, "green"),
]

for shape in shapes:
    shape.describe()

print(f"Total area: {sum(s.area() for s in shapes):.2f}")
print(f"Largest: {max(shapes, key=lambda s: s.area()).describe()}")
```

---

## Abstract Classes in System Design: Payment Gateway

```python
from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    """Contract that every payment gateway must fulfill."""

    @abstractmethod
    def connect(self) -> bool:
        """Establish connection to the gateway. Returns True if successful."""
        pass

    @abstractmethod
    def charge(self, amount: float, currency: str) -> dict:
        """
        Charge the customer.
        Returns: {"success": bool, "transaction_id": str, "message": str}
        """
        pass

    @abstractmethod
    def refund(self, transaction_id: str, amount: float) -> bool:
        """Refund a transaction. Returns True if successful."""
        pass

    def process_payment(self, amount, currency="USD"):
        """Template method — uses the abstract methods in a defined sequence."""
        if not self.connect():
            print("Gateway connection failed")
            return None
        result = self.charge(amount, currency)
        if result["success"]:
            print(f"Payment of {currency} ${amount:.2f} successful! "
                  f"TX: {result['transaction_id']}")
        else:
            print(f"Payment failed: {result['message']}")
        return result


class StripeGateway(PaymentGateway):
    def __init__(self, api_key):
        self.api_key = api_key

    def connect(self):
        print("Stripe: connecting...")
        return True

    def charge(self, amount, currency):
        print(f"Stripe: charging {currency} ${amount:.2f}")
        return {"success": True, "transaction_id": "stripe_tx_001", "message": "OK"}

    def refund(self, transaction_id, amount):
        print(f"Stripe: refunding ${amount:.2f} for {transaction_id}")
        return True


class PayPalGateway(PaymentGateway):
    def __init__(self, client_id, secret):
        self.client_id = client_id
        self.secret    = secret

    def connect(self):
        print("PayPal: authenticating...")
        return True

    def charge(self, amount, currency):
        print(f"PayPal: processing {currency} ${amount:.2f}")
        return {"success": True, "transaction_id": "paypal_tx_001", "message": "OK"}

    def refund(self, transaction_id, amount):
        print(f"PayPal: initiating refund of ${amount:.2f}")
        return True


stripe = StripeGateway("sk_test_123")
paypal = PayPalGateway("client_id", "secret")

stripe.process_payment(99.99)
paypal.process_payment(49.99, "EUR")
stripe.refund("stripe_tx_001", 99.99)
```

---

## Abstract Properties

You can also make **properties** abstract:

```python
from abc import ABC, abstractmethod

class Vehicle(ABC):

    @property
    @abstractmethod
    def fuel_type(self) -> str:
        pass

    @property
    @abstractmethod
    def max_speed(self) -> int:
        pass

    def describe(self):
        print(f"{type(self).__name__}: {self.fuel_type}, max {self.max_speed} km/h")


class Car(Vehicle):
    @property
    def fuel_type(self):
        return "Gasoline"

    @property
    def max_speed(self):
        return 200


class ElectricBike(Vehicle):
    @property
    def fuel_type(self):
        return "Electric"

    @property
    def max_speed(self):
        return 45


for v in [Car(), ElectricBike()]:
    v.describe()
```

---

## Abstract Class vs Interface (Python perspective)

Python doesn't have a dedicated `interface` keyword like Java. An **interface** in Python is an abstract class where **all methods are abstract**:

```python
class Printable(ABC):       # Interface: all methods abstract
    @abstractmethod
    def print_data(self): pass

class Saveable(ABC):        # Interface
    @abstractmethod
    def save(self): pass

class Loadable(ABC):        # Interface
    @abstractmethod
    def load(self): pass

class Document(Printable, Saveable, Loadable):   # implements all "interfaces"
    def print_data(self):
        print("Printing document...")

    def save(self):
        print("Saving document...")

    def load(self):
        print("Loading document...")


doc = Document()
doc.print_data()
doc.save()
print(isinstance(doc, Printable))  # True
print(isinstance(doc, Saveable))   # True
```

---

## Key Takeaways

| Feature | Description |
|---------|-------------|
| `ABC` | Abstract Base Class — inherit from it to make a class abstract |
| `@abstractmethod` | Forces subclasses to implement this method |
| Instantiation | Abstract classes cannot be instantiated directly |
| Concrete method | Non-abstract methods in abstract classes ARE inherited |
| Interface pattern | Abstract class where ALL methods are abstract |

**When to use abstract classes:**
- When you want to enforce a contract across multiple implementations
- When you have shared behavior AND abstract requirements (use concrete + abstract methods)
- In system design when defining interfaces for pluggable components (payment gateways, loggers, storage backends)

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase1_OOP_Fundamentals/Day08_Abstract_Classes
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 9: Magic / Dunder Methods** — Python's special methods that let your classes work with built-in operators and functions like `len()`, `str()`, `+`, `==`, `[]`, and more.
