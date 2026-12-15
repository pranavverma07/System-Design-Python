# Day 1: Classes & Objects

## Learning Objectives
By end of today you will:
- Understand *why* classes exist and what problem they solve
- Define a class and instantiate objects from it
- Add attributes and methods to a class
- Fully understand what `self` means and why it exists

---

## The Problem Classes Solve

Imagine building a banking app for 1000 accounts. Without classes:

```python
# Without classes — impossible to scale
account1_number = "ACC001"
account1_owner  = "Alice"
account1_balance = 5000

account2_number = "ACC002"
account2_owner  = "Bob"
account2_balance = 3200

# Depositing to account1:
account1_balance += 500
```

With 1000 accounts this becomes unmanageable. You'd have 3000+ variables and no clean way to "deposit to account 47". **Classes solve this.**

---

## What is a Class?

A **class** is a blueprint or template. It defines:
- What **data** each object holds → called **attributes**
- What **actions** each object can do → called **methods**

Real-world analogy:
| Analogy | Class | Object |
|---------|-------|--------|
| Architecture | House blueprint | An actual house |
| Manufacturing | Car mould | A specific Toyota Camry |
| Biology | Human DNA template | You, the person |

Many objects can be created from one class. Each object is **independent** — its own data, its own state.

---

## Defining a Class

```python
class ClassName:
    # body goes here
    pass
```

**Naming convention:** Always use **PascalCase** — `BankAccount`, `TrafficLight`, `UserProfile`.

```python
class BankAccount:
    pass  # empty class, valid Python

# Creating objects (called "instantiation")
account1 = BankAccount()
account2 = BankAccount()

print(type(account1))   # <class '__main__.BankAccount'>
print(account1 is account2)  # False — two separate objects
```

---

## Adding Attributes to Objects

You can set attributes on objects directly (the `__init__` way comes in Day 2):

```python
class BankAccount:
    pass

account1 = BankAccount()
account1.owner   = "Alice"
account1.balance = 5000

account2 = BankAccount()
account2.owner   = "Bob"
account2.balance = 3200

print(account1.owner)    # Alice
print(account2.balance)  # 3200

# They are completely independent
account1.balance += 500
print(account1.balance)  # 5500
print(account2.balance)  # 3200 — unchanged
```

---

## Adding Methods

A **method** is a function defined inside a class. It defines what an object *can do*.

```python
class BankAccount:

    def show_info(self):
        print(f"Owner: {self.owner} | Balance: ${self.balance}")

    def deposit(self, amount):
        self.balance += amount
        print(f"Deposited ${amount}. New balance: ${self.balance}")

    def withdraw(self, amount):
        if amount <= self.balance:
            self.balance -= amount
            print(f"Withdrew ${amount}. New balance: ${self.balance}")
        else:
            print("Insufficient funds!")


account1 = BankAccount()
account1.owner   = "Alice"
account1.balance = 5000

account1.show_info()          # Owner: Alice | Balance: $5000
account1.deposit(500)         # Deposited $500. New balance: $5500
account1.withdraw(200)        # Withdrew $200. New balance: $5300
account1.withdraw(10000)      # Insufficient funds!
```

---

## Understanding `self` — The Most Important Concept Today

Every instance method's first parameter is `self`. It is **the object that called the method**.

When you write:
```python
account1.deposit(500)
```

Python internally translates this to:
```python
BankAccount.deposit(account1, 500)
              #      ↑ self     ↑ amount
```

So inside `deposit`, `self` is `account1`. That's how the method knows *whose* balance to change.

**Rules:**
1. `self` is always the first parameter of an instance method
2. By convention it's named `self` — never change this
3. You never pass `self` when calling — Python injects it automatically

```python
class Dog:

    def bark(self):
        print(f"{self.name} says: Woof!")

    def fetch(self, item):
        print(f"{self.name} fetched the {item}!")


rex  = Dog()
rex.name  = "Rex"
luna = Dog()
luna.name = "Luna"

rex.bark()          # Rex says: Woof!
luna.bark()         # Luna says: Woof!
rex.fetch("ball")   # Rex fetched the ball!
```

---

## Complete Example: Car

```python
class Car:

    def accelerate(self):
        self.speed += 20
        print(f"{self.brand} speeds up to {self.speed} km/h")

    def brake(self):
        self.speed = max(0, self.speed - 20)
        print(f"{self.brand} slows to {self.speed} km/h")

    def honk(self):
        print(f"{self.brand}: Beep beep!")

    def show_info(self):
        print(f"Brand: {self.brand} | Color: {self.color} | Speed: {self.speed} km/h")


car1 = Car()
car1.brand = "Toyota"
car1.color = "Red"
car1.speed = 0

car2 = Car()
car2.brand = "BMW"
car2.color = "Black"
car2.speed = 0

car1.accelerate()   # Toyota speeds up to 20 km/h
car2.accelerate()   # BMW speeds up to 20 km/h
car2.accelerate()   # BMW speeds up to 40 km/h
car1.show_info()    # Brand: Toyota | Color: Red | Speed: 20 km/h
car2.show_info()    # Brand: BMW | Color: Black | Speed: 40 km/h
car1.brake()        # Toyota slows to 0 km/h
```

---

## Key Takeaways

| Concept | What It Means |
|---------|---------------|
| **Class** | Blueprint / template |
| **Object** | A specific instance built from a class |
| **Attribute** | Data stored on an object (e.g., `car.speed`) |
| **Method** | Function defined inside a class |
| **`self`** | Reference to the current object inside a method |
| **Instantiation** | Creating an object: `obj = ClassName()` |

---

## Common Mistakes

```python
# Mistake 1: Forgetting self in the method signature
class Wrong:
    def greet():        # Missing self!
        print("Hello")

obj = Wrong()
obj.greet()  # TypeError: greet() takes 0 arguments but 1 was given

# Fix: Always include self
class Right:
    def greet(self):
        print("Hello")


# Mistake 2: Using an attribute that was never set
class Person:
    pass

p = Person()
print(p.name)   # AttributeError: 'Person' object has no attribute 'name'
# Fix: set the attribute first:  p.name = "Alice"


# Mistake 3: Confusing class name and object name
class Car:
    def show(self):
        print(self.brand)

Car.show()   # TypeError — Car is the class, not an object
# Fix: create an object first
my_car = Car()
my_car.brand = "Toyota"
my_car.show()
```

---

## Exercises

See `exercises.py` for today's practice problems (4 exercises, easy → hard).

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase1_OOP_Fundamentals/Day01_Classes_Objects
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 2: Constructors & Variables** — The proper way to set attributes on creation using `__init__`, and the difference between instance variables (per-object) and class variables (shared by all).
