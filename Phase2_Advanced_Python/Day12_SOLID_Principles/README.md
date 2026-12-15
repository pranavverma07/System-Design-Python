# Day 12: SOLID Principles

## Learning Objectives
By end of today you will:
- Know all 5 SOLID principles by name and meaning
- Identify violations of each principle in code
- Apply each principle to improve design
- Understand why SOLID matters in system design interviews

---

## What is SOLID?

SOLID is an acronym for 5 principles of good object-oriented design:

| Letter | Principle | One-liner |
|--------|-----------|-----------|
| **S** | Single Responsibility | One class = one job |
| **O** | Open/Closed | Open for extension, closed for modification |
| **L** | Liskov Substitution | Subclasses must be substitutable for parent |
| **I** | Interface Segregation | Don't force classes to implement unused methods |
| **D** | Dependency Inversion | Depend on abstractions, not concretes |

---

## S — Single Responsibility Principle

**"A class should have only one reason to change."**

```python
# VIOLATION: This class does too many things
class UserManager:
    def __init__(self, db_url):
        self.db_url = db_url

    def create_user(self, name, email):   # user management
        ...

    def get_user(self, user_id):          # user management
        ...

    def send_welcome_email(self, user):   # email sending!
        ...

    def generate_report(self, users):     # report generation!
        ...

    def save_to_csv(self, data):          # file export!
        ...
```

This class changes if: user logic changes, email service changes, report format changes, CSV format changes. Too many reasons to change.

```python
# FIXED: Each class has one responsibility

class UserRepository:
    def create(self, name, email): ...
    def find_by_id(self, user_id): ...
    def find_all(self): ...

class EmailService:
    def send_welcome(self, user): ...
    def send_notification(self, user, message): ...

class ReportGenerator:
    def generate_user_report(self, users): ...

class CSVExporter:
    def export(self, data, filename): ...

# UserService coordinates them — still one responsibility: orchestration
class UserService:
    def __init__(self, repo, email_service):
        self._repo  = repo
        self._email = email_service

    def register_user(self, name, email):
        user = self._repo.create(name, email)
        self._email.send_welcome(user)
        return user
```

---

## O — Open/Closed Principle

**"Open for extension, closed for modification."**

You should be able to add new behavior **without changing existing code**.

```python
# VIOLATION: Adding a new discount type requires modifying this function
def calculate_discount(order, customer_type):
    if customer_type == "regular":
        return order.total * 0.05
    elif customer_type == "premium":
        return order.total * 0.15
    elif customer_type == "vip":
        return order.total * 0.25
    # Every new type requires modifying this function!
```

```python
# FIXED: Use polymorphism — new discount types extend, not modify

from abc import ABC, abstractmethod

class DiscountStrategy(ABC):
    @abstractmethod
    def calculate(self, order_total: float) -> float:
        pass

class RegularDiscount(DiscountStrategy):
    def calculate(self, total): return total * 0.05

class PremiumDiscount(DiscountStrategy):
    def calculate(self, total): return total * 0.15

class VIPDiscount(DiscountStrategy):
    def calculate(self, total): return total * 0.25

class NewUserDiscount(DiscountStrategy):   # NEW — no existing code changed!
    def calculate(self, total): return total * 0.20

class Order:
    def __init__(self, items, discount_strategy: DiscountStrategy):
        self._items    = items
        self._discount = discount_strategy

    @property
    def total(self):
        return sum(item["price"] for item in self._items)

    @property
    def final_price(self):
        return self.total - self._discount.calculate(self.total)


order = Order([{"name": "Laptop", "price": 1000}], VIPDiscount())
print(f"Final price: ${order.final_price:.2f}")  # $750.00
```

---

## L — Liskov Substitution Principle

**"If S is a subtype of T, objects of type S can replace objects of type T without breaking correctness."**

In plain English: **subclasses must honor the parent class contract.**

```python
# VIOLATION: Square inherits Rectangle but breaks its contract

class Rectangle:
    def __init__(self, width, height):
        self._width  = width
        self._height = height

    def set_width(self, w):  self._width  = w
    def set_height(self, h): self._height = h
    def area(self): return self._width * self._height

class Square(Rectangle):
    def set_width(self, w):     # override — breaks Liskov!
        self._width = self._height = w

    def set_height(self, h):    # override — breaks Liskov!
        self._width = self._height = h


def enlarge(rect: Rectangle):
    rect.set_width(10)
    rect.set_height(5)
    assert rect.area() == 50, f"Expected 50, got {rect.area()}"

r = Rectangle(2, 3)
enlarge(r)   # OK — area is 50

s = Square(5, 5)
enlarge(s)   # Fails! area is 25, not 50. Square breaks the Rectangle contract.
```

```python
# FIXED: Don't make Square inherit Rectangle; use a common base

class Shape(ABC):
    @abstractmethod
    def area(self): pass

class Rectangle(Shape):
    def __init__(self, width, height):
        self.width  = width
        self.height = height
    def area(self): return self.width * self.height

class Square(Shape):
    def __init__(self, side):
        self.side = side
    def area(self): return self.side ** 2

# Both work as Shape — Liskov is satisfied
for shape in [Rectangle(10, 5), Square(7)]:
    print(shape.area())
```

---

## I — Interface Segregation Principle

**"Clients should not be forced to depend on methods they don't use."**

```python
# VIOLATION: Fat interface forces all implementers to implement ALL methods

from abc import ABC, abstractmethod

class AllInOnePrinter(ABC):   # too broad!
    @abstractmethod
    def print_doc(self): pass
    @abstractmethod
    def scan(self): pass
    @abstractmethod
    def fax(self): pass
    @abstractmethod
    def copy(self): pass

class BasicPrinter(AllInOnePrinter):
    def print_doc(self): print("Printing...")
    def scan(self): raise NotImplementedError("No scanner!")   # forced!
    def fax(self):  raise NotImplementedError("No fax!")       # forced!
    def copy(self): raise NotImplementedError("No copier!")    # forced!
```

```python
# FIXED: Segregate into small, focused interfaces

class Printable(ABC):
    @abstractmethod
    def print_doc(self): pass

class Scannable(ABC):
    @abstractmethod
    def scan(self): pass

class Faxable(ABC):
    @abstractmethod
    def fax(self): pass


class BasicPrinter(Printable):   # only implements what it can do
    def print_doc(self):
        print("Printing document...")


class OfficePrinter(Printable, Scannable, Faxable):   # implements all three
    def print_doc(self): print("Office printer: printing")
    def scan(self):      print("Office printer: scanning")
    def fax(self):       print("Office printer: faxing")


def print_document(printer: Printable):
    printer.print_doc()

print_document(BasicPrinter())
print_document(OfficePrinter())
```

---

## D — Dependency Inversion Principle

**"High-level modules should not depend on low-level modules. Both should depend on abstractions."**

```python
# VIOLATION: High-level UserService directly depends on low-level MySQLDatabase

class MySQLDatabase:
    def save_user(self, user):
        print(f"Saving {user} to MySQL")

class UserService:   # tightly coupled to MySQL!
    def __init__(self):
        self.db = MySQLDatabase()   # hardcoded dependency!

    def register(self, name):
        self.db.save_user(name)

# To switch to PostgreSQL, you must MODIFY UserService!
```

```python
# FIXED: Depend on an abstraction (interface), inject the concrete implementation

from abc import ABC, abstractmethod

class Database(ABC):   # abstraction
    @abstractmethod
    def save_user(self, user): pass

    @abstractmethod
    def find_user(self, user_id): pass


class MySQLDatabase(Database):
    def save_user(self, user):
        print(f"MySQL: saving {user}")

    def find_user(self, user_id):
        print(f"MySQL: finding user {user_id}")
        return {"id": user_id, "name": "Alice"}


class MongoDatabase(Database):
    def save_user(self, user):
        print(f"MongoDB: inserting {user}")

    def find_user(self, user_id):
        print(f"MongoDB: querying {user_id}")
        return {"_id": user_id, "name": "Alice"}


class InMemoryDatabase(Database):
    def __init__(self):
        self._store = {}

    def save_user(self, user):
        self._store[user["id"]] = user

    def find_user(self, user_id):
        return self._store.get(user_id)


class UserService:   # depends on abstraction, not concrete
    def __init__(self, database: Database):   # injected
        self._db = database

    def register(self, user_id, name):
        user = {"id": user_id, "name": name}
        self._db.save_user(user)
        return user

    def get_user(self, user_id):
        return self._db.find_user(user_id)


# Swap databases without touching UserService!
mysql_service  = UserService(MySQLDatabase())
mongo_service  = UserService(MongoDatabase())
test_service   = UserService(InMemoryDatabase())   # for tests!

mysql_service.register("1", "Alice")
mongo_service.register("1", "Alice")
```

---

## Putting It All Together

Good class design follows ALL 5 principles simultaneously:
- **S**: Each class has one job
- **O**: Add features by adding classes, not modifying existing ones
- **L**: Subclasses are fully compatible replacements for their parents
- **I**: Interfaces are small and specific
- **D**: High-level code depends on abstractions, not implementations

---

## Key Takeaways

| Principle | "Red flag" violation | Fix |
|-----------|---------------------|-----|
| S | Class does 5+ unrelated things | Split into focused classes |
| O | Adding features requires editing existing classes | Use polymorphism / strategy |
| L | Subclass overrides parent in a way that breaks callers | Fix hierarchy or use composition |
| I | Class has `raise NotImplementedError` for methods it doesn't need | Split the interface |
| D | `self.db = MySQLDatabase()` (hardcoded) | Inject via constructor |

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase2_Advanced_Python/Day12_SOLID_Principles
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 13: Creational Design Patterns** — Singleton, Factory, and Builder patterns that govern *how objects are created* in your system.
