# Day 4: Encapsulation

## Learning Objectives
By end of today you will:
- Understand what encapsulation means and why it matters
- Use private (`__`) and protected (`_`) naming conventions
- Know about name mangling in Python
- Write classes that protect their internal data
- Understand how encapsulation prevents bugs in large systems

---

## What is Encapsulation?

Encapsulation means **bundling data and the methods that work on that data together**, while **hiding the internal details** from outside code.

Think of it like a bank vault:
- You (the user) interact with the vault through a limited interface: deposit slot, withdrawal window
- The internal mechanisms (locks, alarms, counters) are hidden from you
- You can't just reach in and take money directly

Without encapsulation:
```python
class BankAccount:
    def __init__(self, owner, balance):
        self.owner   = owner
        self.balance = balance  # public — anyone can touch it


acc = BankAccount("Alice", 5000)
acc.balance = -999999    # This should be IMPOSSIBLE!
acc.balance = "hello"    # This makes no sense but Python allows it!
print(acc.balance)       # hello — broken state
```

Encapsulation prevents this kind of corruption.

---

## Access Levels in Python

Python uses **naming conventions** (not true enforcement) to signal access levels:

| Convention | Meaning | Enforced? |
|-----------|---------|-----------|
| `name` | Public — anyone can use | No restrictions |
| `_name` | Protected — "please don't touch from outside" | Just a hint/convention |
| `__name` | Private — name mangling applied | Harder to access from outside |

---

## Public Attributes (Default)

```python
class Person:
    def __init__(self, name, age):
        self.name = name   # public
        self.age  = age    # public


p = Person("Alice", 25)
p.name = "Bob"    # allowed
p.age  = -5       # allowed — but logically wrong!
```

No protection. Fine for simple data objects, but risky for important system state.

---

## Protected Attributes: Single Underscore `_`

A single underscore is a **convention** that signals: "This is internal — don't access from outside unless you know what you're doing."

Python does **not** enforce this — it's a gentleman's agreement between developers.

```python
class Employee:

    def __init__(self, name, salary):
        self.name    = name      # public
        self._salary = salary    # protected — internal, but accessible

    def get_salary(self):
        return self._salary

    def give_raise(self, percent):
        self._salary *= (1 + percent / 100)
        print(f"{self.name}'s new salary: ${self._salary:.0f}")


emp = Employee("Alice", 80000)
emp.give_raise(10)

# You CAN access it but you SHOULDN'T
print(emp._salary)   # Works, but you're violating the convention
```

Use `_` when:
- The attribute is used internally by subclasses (inheritance)
- You want to signal "internal implementation detail" without strict enforcement

---

## Private Attributes: Double Underscore `__`

A double underscore triggers **name mangling**: Python renames `__attr` to `_ClassName__attr`. This makes accidental access from outside harder (but not impossible).

```python
class BankAccount:

    def __init__(self, owner, balance):
        self.owner    = owner        # public
        self.__balance = balance     # private — name mangled to _BankAccount__balance

    def deposit(self, amount):
        if amount > 0:
            self.__balance += amount
        else:
            print("Deposit amount must be positive")

    def withdraw(self, amount):
        if 0 < amount <= self.__balance:
            self.__balance -= amount
        else:
            print("Invalid withdrawal")

    def get_balance(self):
        return self.__balance


acc = BankAccount("Alice", 5000)
acc.deposit(500)
acc.withdraw(200)
print(acc.get_balance())   # 5300

# Direct access fails
# print(acc.__balance)     # AttributeError!

# Name mangling — still possible but explicit violation
print(acc._BankAccount__balance)   # 5300 — works but never do this
```

---

## Building a Proper Encapsulated Class

Here's how to design a well-encapsulated class:

```python
class SmartThermostat:
    """
    Controls temperature with validation and logging.
    External code can only interact through defined methods.
    """

    MIN_TEMP = 10   # class constants — public is fine for constants
    MAX_TEMP = 35

    def __init__(self, room_name, initial_temp=20):
        self.__room_name  = room_name
        self.__current_temp = initial_temp
        self.__target_temp  = initial_temp
        self.__is_on        = False
        self.__history      = []   # internal audit log

    # --- Public interface ---
    def turn_on(self):
        self.__is_on = True
        self.__log("System turned ON")
        print(f"Thermostat ON | Room: {self.__room_name}")

    def turn_off(self):
        self.__is_on = False
        self.__log("System turned OFF")
        print(f"Thermostat OFF | Room: {self.__room_name}")

    def set_target(self, temp):
        if not self.__is_on:
            print("Turn on the thermostat first")
            return
        if not self.__is_valid_temp(temp):
            print(f"Temperature must be between {self.MIN_TEMP} and {self.MAX_TEMP}°C")
            return
        self.__target_temp = temp
        self.__log(f"Target set to {temp}°C")
        print(f"Target temperature: {temp}°C")

    def get_status(self):
        print(f"Room: {self.__room_name}")
        print(f"Status: {'ON' if self.__is_on else 'OFF'}")
        print(f"Current: {self.__current_temp}°C | Target: {self.__target_temp}°C")

    # --- Private methods (internal helpers) ---
    def __log(self, event):
        self.__history.append(event)

    def __is_valid_temp(self, temp):
        return self.MIN_TEMP <= temp <= self.MAX_TEMP


t = SmartThermostat("Living Room", 18)
t.get_status()
t.set_target(22)       # "Turn on first"
t.turn_on()
t.set_target(22)       # OK
t.set_target(50)       # Out of range
t.get_status()
```

---

## The Real Power: Validation on Set

Encapsulation lets you validate data before storing it. This prevents your object from ever being in an invalid state:

```python
class Student:

    def __init__(self, name, gpa):
        self.__name = self.__validate_name(name)
        self.__gpa  = self.__validate_gpa(gpa)

    def set_name(self, name):
        self.__name = self.__validate_name(name)

    def set_gpa(self, gpa):
        self.__gpa = self.__validate_gpa(gpa)

    def get_name(self):
        return self.__name

    def get_gpa(self):
        return self.__gpa

    def show(self):
        print(f"Student: {self.__name} | GPA: {self.__gpa:.2f}")

    # Private validation helpers
    def __validate_name(self, name):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Name must be a non-empty string")
        return name.strip()

    def __validate_gpa(self, gpa):
        if not isinstance(gpa, (int, float)) or not (0.0 <= gpa <= 4.0):
            raise ValueError("GPA must be between 0.0 and 4.0")
        return float(gpa)


s = Student("Alice", 3.8)
s.show()

s.set_gpa(4.0)       # OK
s.show()

try:
    s.set_gpa(5.0)   # Raises ValueError
except ValueError as e:
    print(f"Error: {e}")

try:
    s = Student("", 3.0)  # Raises ValueError
except ValueError as e:
    print(f"Error: {e}")
```

---

## Private vs Protected — When to Use Which

```
Is this an implementation detail that MUST be protected from corruption?
    YES → Use __ (double underscore)
    Examples: balance, password_hash, internal state machine

Is this something subclasses should be able to access/override but outsiders shouldn't?
    YES → Use _ (single underscore)
    Examples: internal cache, helper data, template methods

Is this part of the public API that external code should use?
    YES → No underscore (public)
    Examples: deposit(), get_balance(), display()
```

---

## Key Takeaways

1. Encapsulation = hiding internal state + exposing a controlled interface
2. `_name` = "protected" — convention only, no enforcement
3. `__name` = "private" — Python applies name mangling (`_ClassName__name`)
4. Private methods (`__method`) work the same way
5. Validation in setters prevents your objects from ever having invalid state
6. Good encapsulation makes your classes safer to use and easier to change internally

---

## Common Mistakes

```python
# Mistake 1: Accessing __ attributes from outside
class Wallet:
    def __init__(self, amount):
        self.__amount = amount

w = Wallet(100)
print(w.__amount)    # AttributeError
# Fix: use the getter or the mangled name (only for debugging)


# Mistake 2: Over-privatizing (everything becomes __) 
# Don't make everything private — only what needs protection.
# Too much encapsulation makes classes hard to test and extend.

# Mistake 3: Forgetting to provide a public interface
class BadDesign:
    def __init__(self, x):
        self.__x = x   # private, but no getter!
    # Now no one can ever read __x
```

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase1_OOP_Fundamentals/Day04_Encapsulation
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 5: Inheritance** — One of the most powerful OOP concepts. Learn how to build new classes on top of existing ones, reusing and extending behavior with `super()`.
