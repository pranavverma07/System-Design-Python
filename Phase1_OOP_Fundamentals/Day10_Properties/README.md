# Day 10: Properties, Getters & Setters

## Learning Objectives
By end of today you will:
- Understand why raw attribute access can be problematic
- Use `@property` for controlled attribute access (the Pythonic way)
- Use `@property.setter` and `@property.deleter`
- Know when to use properties vs regular attributes vs explicit getters/setters
- This completes Phase 1 — you're OOP-ready!

---

## The Problem: Attributes Need Validation

```python
class Circle:
    def __init__(self, radius):
        self.radius = radius   # no validation!

c = Circle(5)
c.radius = -10   # Invalid! A circle with negative radius makes no sense
print(c.radius)  # -10 — broken state accepted silently
```

Option 1 (Java-style): Write explicit `get_radius()` / `set_radius()` methods.  
Option 2 (Pythonic): Use `@property`.

---

## `@property` — Controlled Attribute Access

The `@property` decorator lets you define a **getter** that looks like a plain attribute from outside:

```python
class Circle:
    def __init__(self, radius):
        self._radius = radius   # store in private/protected attribute

    @property
    def radius(self):
        return self._radius

    @radius.setter
    def radius(self, value):
        if value < 0:
            raise ValueError("Radius cannot be negative")
        self._radius = value

    @property
    def area(self):
        return 3.14159 * self._radius ** 2


c = Circle(5)
print(c.radius)   # 5   ← looks like attribute access, actually calls getter
print(c.area)     # 78.53975   ← computed on the fly
c.radius = 10     # calls setter
print(c.radius)   # 10

try:
    c.radius = -3   # raises ValueError
except ValueError as e:
    print(e)
```

**From the outside, `c.radius` looks exactly like a plain attribute.** That's the beauty — you can add validation later without changing the interface.

---

## Read-Only Properties

Omit the setter to make a property read-only:

```python
class BankAccount:
    def __init__(self, owner, balance):
        self.__owner   = owner
        self.__balance = balance

    @property
    def owner(self):           # read-only
        return self.__owner

    @property
    def balance(self):         # read-only
        return self.__balance

    @property
    def is_overdrawn(self):    # computed property
        return self.__balance < 0

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit must be positive")
        self.__balance += amount

    def withdraw(self, amount):
        if amount > self.__balance:
            raise ValueError("Insufficient funds")
        self.__balance -= amount


acc = BankAccount("Alice", 1000)
print(acc.owner)       # Alice
print(acc.balance)     # 1000
acc.deposit(500)
print(acc.balance)     # 1500

try:
    acc.owner = "Bob"  # AttributeError: can't set attribute
except AttributeError as e:
    print(f"Can't change owner: {e}")
```

---

## `@property.deleter`

```python
class User:
    def __init__(self, username, email):
        self._username = username
        self._email    = email

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        if "@" not in value:
            raise ValueError("Invalid email")
        self._email = value

    @email.deleter
    def email(self):
        print("Email removed")
        self._email = None


u = User("alice", "alice@example.com")
print(u.email)         # alice@example.com
u.email = "newalice@example.com"
print(u.email)         # newalice@example.com
del u.email            # Email removed
print(u.email)         # None
```

---

## Computed Properties

Properties don't have to store values — they can compute them on the fly:

```python
class Rectangle:
    def __init__(self, width, height):
        self.width  = width
        self.height = height

    @property
    def area(self):
        return self.width * self.height

    @property
    def perimeter(self):
        return 2 * (self.width + self.height)

    @property
    def is_square(self):
        return self.width == self.height

    @property
    def diagonal(self):
        return (self.width ** 2 + self.height ** 2) ** 0.5


r = Rectangle(5, 3)
print(r.area)        # 15   ← computed, no stored value
print(r.perimeter)   # 16
print(r.is_square)   # False
print(r.diagonal)    # 5.83...

r.width = 4          # change width
print(r.area)        # 12   ← automatically updates!
```

---

## Complete Example: Temperature with Multiple Units

```python
class Temperature:
    """Store temperature in Kelvin internally; expose Celsius and Fahrenheit via properties."""

    ABSOLUTE_ZERO_K = 0

    def __init__(self, celsius=0):
        self.celsius = celsius   # uses the setter for validation

    @property
    def celsius(self):
        return self._kelvin - 273.15

    @celsius.setter
    def celsius(self, value):
        if value < -273.15:
            raise ValueError(f"Temperature below absolute zero: {value}°C")
        self._kelvin = value + 273.15

    @property
    def fahrenheit(self):
        return self.celsius * 9 / 5 + 32

    @fahrenheit.setter
    def fahrenheit(self, value):
        self.celsius = (value - 32) * 5 / 9

    @property
    def kelvin(self):
        return self._kelvin

    @kelvin.setter
    def kelvin(self, value):
        if value < 0:
            raise ValueError("Kelvin cannot be negative")
        self._kelvin = value

    def __repr__(self):
        return f"{self.celsius:.2f}°C / {self.fahrenheit:.2f}°F / {self.kelvin:.2f}K"


t = Temperature(25)
print(t)               # 25.00°C / 77.00°F / 298.15K

t.fahrenheit = 212     # set via Fahrenheit property
print(t)               # 100.00°C / 212.00°F / 373.15K

t.kelvin = 273.15      # set via Kelvin property
print(t)               # 0.00°C / 32.00°F / 273.15K

try:
    t.celsius = -300   # below absolute zero
except ValueError as e:
    print(e)
```

---

## When to Use What?

```
Plain attribute (self.x = value)
    → Simple data that needs no validation or computation
    → OK for internal/protected state

@property with getter only
    → Read-only attribute (no setter)
    → Computed value derived from other attributes

@property with getter + setter
    → Attribute that needs validation on write
    → Attribute that should trigger side effects on write

Explicit get_x()/set_x() methods
    → Almost never needed in Python
    → Only when the operation has significant cost and you want to signal that
    → Or when you need extra parameters beyond the value
```

---

## Key Takeaways

1. `@property` creates a **getter** — access like `obj.attr` but actually calls a method
2. `@attr.setter` creates a **setter** — called when you do `obj.attr = value`
3. `@attr.deleter` creates a **deleter** — called when you do `del obj.attr`
4. A property without a setter is **read-only**
5. Computed properties (like `area`, `is_square`) don't store data — they derive it
6. Properties maintain **interface stability** — add validation later without breaking callers

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase1_OOP_Fundamentals/Day10_Properties
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Phase 1 Complete!

You now know everything you need for OOP in Python:

| Day | Concept | Mastered? |
|-----|---------|-----------|
| 1 | Classes & Objects | ✓ |
| 2 | Constructors & Variables | ✓ |
| 3 | Instance, Class & Static Methods | ✓ |
| 4 | Encapsulation | ✓ |
| 5 | Inheritance | ✓ |
| 6 | Multiple Inheritance & MRO | ✓ |
| 7 | Polymorphism & Duck Typing | ✓ |
| 8 | Abstract Classes | ✓ |
| 9 | Magic Methods | ✓ |
| 10 | Properties | ✓ |

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Next Up
**Phase 2 — Day 11: Composition vs Inheritance** — The most important design decision in OOP: when to use "is-a" (inheritance) vs "has-a" (composition). This shapes everything in system design.
