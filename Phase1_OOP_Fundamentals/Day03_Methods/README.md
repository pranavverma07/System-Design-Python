# Day 3: Instance, Class & Static Methods

## Learning Objectives
By end of today you will:
- Know the 3 types of methods in Python classes
- Choose the right method type for any situation
- Use `@classmethod` and `@staticmethod` decorators correctly
- Understand why this distinction matters in real system design

---

## The 3 Types of Methods

Python has exactly three types of methods in a class. They differ in *what they receive as their first argument*:

| Type | Decorator | First Arg | Accesses |
|------|-----------|-----------|----------|
| Instance method | (none) | `self` — the object | Instance vars + class vars |
| Class method | `@classmethod` | `cls` — the class itself | Class vars only |
| Static method | `@staticmethod` | (nothing) | Neither — utility functions |

---

## 1. Instance Methods (You Already Know These)

Instance methods receive `self` and operate on a **specific object's data**.

```python
class Circle:

    pi = 3.14159

    def __init__(self, radius):
        self.radius = radius   # instance variable

    def area(self):            # instance method — uses self
        return Circle.pi * self.radius ** 2

    def circumference(self):   # instance method
        return 2 * Circle.pi * self.radius

    def scale(self, factor):   # instance method — modifies the object
        self.radius *= factor


c = Circle(5)
print(c.area())           # 78.53975
print(c.circumference())  # 31.4159
c.scale(2)
print(c.radius)           # 10
```

Use instance methods when the behavior **depends on the specific object's state**.

---

## 2. Class Methods

Class methods receive `cls` (the class itself) instead of `self`. They can access **class variables** but not instance variables (because there's no specific object).

**Decorated with `@classmethod`.**

```python
class BankAccount:

    bank_name     = "Python Bank"
    interest_rate = 0.05
    total_accounts = 0

    def __init__(self, owner, balance):
        self.owner   = owner
        self.balance = balance
        BankAccount.total_accounts += 1

    # --- Class methods ---
    @classmethod
    def get_bank_name(cls):
        return cls.bank_name

    @classmethod
    def change_interest_rate(cls, new_rate):
        cls.interest_rate = new_rate
        print(f"Interest rate updated to {new_rate * 100}%")

    @classmethod
    def get_total_accounts(cls):
        print(f"Total accounts at {cls.bank_name}: {cls.total_accounts}")


acc1 = BankAccount("Alice", 5000)
acc2 = BankAccount("Bob", 3000)

BankAccount.get_total_accounts()     # Total accounts at Python Bank: 2
BankAccount.change_interest_rate(0.07)
print(BankAccount.get_bank_name())   # Python Bank
```

### Alternative Constructors — The Most Common Use of `@classmethod`

The most important use of class methods is providing **multiple ways to create an object**:

```python
class Employee:

    def __init__(self, name, department, salary):
        self.name       = name
        self.department = department
        self.salary     = salary

    @classmethod
    def from_string(cls, employee_string):
        """Create Employee from a CSV-like string: 'Alice,Engineering,90000'"""
        name, dept, salary = employee_string.split(",")
        return cls(name, dept, int(salary))

    @classmethod
    def from_dict(cls, data):
        """Create Employee from a dictionary"""
        return cls(data["name"], data["department"], data["salary"])

    def show(self):
        print(f"{self.name} | {self.department} | ${self.salary}")


# Three ways to create the same Employee
e1 = Employee("Alice", "Engineering", 90000)
e2 = Employee.from_string("Bob,Marketing,75000")
e3 = Employee.from_dict({"name": "Charlie", "department": "Design", "salary": 80000})

e1.show()   # Alice | Engineering | $90000
e2.show()   # Bob | Marketing | $75000
e3.show()   # Charlie | Design | $80000
```

This pattern is everywhere in real codebases (e.g., `datetime.fromtimestamp()`, `dict.fromkeys()`).

---

## 3. Static Methods

Static methods receive **neither `self` nor `cls`**. They're just regular functions that logically belong inside a class — utility/helper functions.

**Decorated with `@staticmethod`.**

```python
class MathHelper:

    @staticmethod
    def add(a, b):
        return a + b

    @staticmethod
    def is_prime(n):
        if n < 2:
            return False
        for i in range(2, int(n ** 0.5) + 1):
            if n % i == 0:
                return False
        return True

    @staticmethod
    def celsius_to_fahrenheit(c):
        return c * 9 / 5 + 32


# Call without creating an object
print(MathHelper.add(3, 4))                  # 7
print(MathHelper.is_prime(17))               # True
print(MathHelper.celsius_to_fahrenheit(100)) # 212.0
```

Static methods are for logic that:
- Is related to the class conceptually
- Doesn't need the object's state (`self`)
- Doesn't need the class itself (`cls`)

### Static Methods in Validation

```python
class BankAccount:

    def __init__(self, owner, balance):
        if not BankAccount.is_valid_balance(balance):
            raise ValueError("Balance cannot be negative")
        self.owner   = owner
        self.balance = balance

    @staticmethod
    def is_valid_balance(amount):
        return isinstance(amount, (int, float)) and amount >= 0

    @staticmethod
    def is_valid_name(name):
        return isinstance(name, str) and len(name.strip()) > 0

    def deposit(self, amount):
        if not BankAccount.is_valid_balance(amount):
            print("Invalid deposit amount")
            return
        self.balance += amount


acc = BankAccount("Alice", 5000)
acc.deposit(-100)         # Invalid deposit amount
acc.deposit(500)
print(acc.balance)        # 5500
```

---

## Putting All Three Together

```python
class Temperature:

    unit = "Celsius"   # default unit for the class

    def __init__(self, celsius):
        self.celsius = celsius

    # ---- Instance Methods ----
    def to_fahrenheit(self):
        return Temperature.celsius_to_fahrenheit(self.celsius)

    def to_kelvin(self):
        return self.celsius + 273.15

    def describe(self):
        print(f"{self.celsius}°C = {self.to_fahrenheit():.1f}°F")

    # ---- Class Methods (alternative constructors) ----
    @classmethod
    def from_fahrenheit(cls, fahrenheit):
        celsius = (fahrenheit - 32) * 5 / 9
        return cls(celsius)

    @classmethod
    def from_kelvin(cls, kelvin):
        return cls(kelvin - 273.15)

    @classmethod
    def set_unit(cls, unit):
        cls.unit = unit

    # ---- Static Methods (pure utility) ----
    @staticmethod
    def celsius_to_fahrenheit(celsius):
        return celsius * 9 / 5 + 32

    @staticmethod
    def is_valid_celsius(value):
        return value >= -273.15   # absolute zero


# Instance method usage
t1 = Temperature(100)
t1.describe()           # 100°C = 212.0°F

# Class method usage (alternative constructors)
t2 = Temperature.from_fahrenheit(32)
t2.describe()           # 0.0°C = 32.0°F

t3 = Temperature.from_kelvin(373.15)
t3.describe()           # 100.0°C = 212.0°F

# Static method usage
print(Temperature.celsius_to_fahrenheit(37))   # 98.6
print(Temperature.is_valid_celsius(-300))       # False
```

---

## How to Choose?

Ask these questions in order:

```
Does this method need to access or modify THIS SPECIFIC OBJECT's data?
    YES → Instance method  (use self)

Does it need to access or modify THE CLASS itself (class vars)?
    YES → Class method  (use @classmethod, cls)

Is it just a utility function related to this class?
    YES → Static method  (use @staticmethod)
```

---

## Key Takeaways

1. **Instance methods** (`self`) — most common, operate on a specific object
2. **Class methods** (`@classmethod`, `cls`) — operate on the class; great for alternative constructors
3. **Static methods** (`@staticmethod`) — utility functions; don't need `self` or `cls`
4. `@classmethod` is called on the class (`BankAccount.change_rate(...)`) or on an object
5. `@staticmethod` is also called on the class — it's just a namespaced function

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase1_OOP_Fundamentals/Day03_Methods
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 4: Encapsulation** — How to hide internal data, protect it from misuse, and expose only what's necessary using private and protected attributes.
