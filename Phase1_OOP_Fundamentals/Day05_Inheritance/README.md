# Day 5: Inheritance

## Learning Objectives
By end of today you will:
- Understand what inheritance is and why it exists
- Define parent and child classes
- Use `super()` to call parent methods
- Override methods in child classes
- Know when inheritance is the right choice

---

## What is Inheritance?

Inheritance lets a class **acquire attributes and methods from another class**, then extend or modify them.

Real-world analogy:
- A **Dog** is an **Animal** — it has all animal properties (eats, breathes, moves) plus dog-specific behavior (barks, fetches)
- A **SavingsAccount** is a **BankAccount** — it has all bank account properties plus specific rules (interest, withdrawal limits)

This is the **"is-a" relationship**:
- Dog **is-a** Animal ✓
- SavingsAccount **is-a** BankAccount ✓
- Car **is-a** Vehicle ✓

---

## Without Inheritance — The Problem

```python
class Dog:
    def __init__(self, name, age):
        self.name = name
        self.age  = age
    def eat(self):
        print(f"{self.name} is eating")
    def sleep(self):
        print(f"{self.name} is sleeping")
    def bark(self):
        print(f"{self.name}: Woof!")

class Cat:
    def __init__(self, name, age):
        self.name = name    # duplicated!
        self.age  = age     # duplicated!
    def eat(self):          # duplicated!
        print(f"{self.name} is eating")
    def sleep(self):        # duplicated!
        print(f"{self.name} is sleeping")
    def meow(self):
        print(f"{self.name}: Meow!")
```

`eat` and `sleep` are identical in both classes. Inheritance eliminates this duplication.

---

## Basic Inheritance Syntax

```python
class ParentClass:
    # shared attributes and methods

class ChildClass(ParentClass):
    # additional/modified behavior
```

The child class **inherits everything** from the parent automatically.

```python
class Animal:
    def __init__(self, name, age):
        self.name = name
        self.age  = age

    def eat(self):
        print(f"{self.name} is eating")

    def sleep(self):
        print(f"{self.name} is sleeping")

    def describe(self):
        print(f"Animal: {self.name}, Age: {self.age}")


class Dog(Animal):     # Dog inherits from Animal
    def bark(self):
        print(f"{self.name}: Woof!")

    def fetch(self, item):
        print(f"{self.name} fetched the {item}!")


class Cat(Animal):     # Cat inherits from Animal
    def meow(self):
        print(f"{self.name}: Meow!")

    def purr(self):
        print(f"{self.name} is purring...")


# Dog and Cat both get eat(), sleep(), describe() for free
rex  = Dog("Rex", 3)
luna = Cat("Luna", 5)

rex.eat()        # Rex is eating     ← inherited from Animal
rex.bark()       # Rex: Woof!        ← Dog's own method
luna.sleep()     # Luna is sleeping  ← inherited from Animal
luna.meow()      # Luna: Meow!       ← Cat's own method
rex.describe()   # Animal: Rex, Age: 3
```

---

## The `super()` Function

`super()` calls a method from the **parent class**. Most commonly used in `__init__` to run the parent's constructor before adding child-specific setup.

```python
class Animal:
    def __init__(self, name, age, sound):
        self.name  = name
        self.age   = age
        self.sound = sound

    def speak(self):
        print(f"{self.name} says {self.sound}")

    def describe(self):
        print(f"{self.name} | Age: {self.age}")


class Dog(Animal):
    def __init__(self, name, age, breed):
        super().__init__(name, age, "Woof")   # call Animal's __init__
        self.breed = breed                      # Dog-specific attribute

    def describe(self):          # override parent's describe
        super().describe()       # call parent's version first
        print(f"Breed: {self.breed}")

    def fetch(self, item):
        print(f"{self.name} fetched the {item}!")


class Cat(Animal):
    def __init__(self, name, age, is_indoor):
        super().__init__(name, age, "Meow")
        self.is_indoor = is_indoor

    def describe(self):
        super().describe()
        print(f"Indoor: {self.is_indoor}")


rex  = Dog("Rex", 3, "German Shepherd")
luna = Cat("Luna", 5, True)

rex.speak()      # Rex says Woof
rex.describe()   # Rex | Age: 3 \n Breed: German Shepherd
rex.fetch("ball")

luna.speak()     # Luna says Meow
luna.describe()  # Luna | Age: 5 \n Indoor: True
```

---

## Method Overriding

A child class can **override** a parent's method to change its behavior:

```python
class Shape:
    def __init__(self, color="white"):
        self.color = color

    def area(self):
        return 0   # base implementation — override in children

    def describe(self):
        print(f"Shape: {type(self).__name__} | Color: {self.color} | Area: {self.area():.2f}")


class Circle(Shape):
    def __init__(self, radius, color="white"):
        super().__init__(color)
        self.radius = radius

    def area(self):   # overrides Shape.area()
        return 3.14159 * self.radius ** 2


class Rectangle(Shape):
    def __init__(self, width, height, color="white"):
        super().__init__(color)
        self.width  = width
        self.height = height

    def area(self):   # overrides Shape.area()
        return self.width * self.height


class Triangle(Shape):
    def __init__(self, base, height, color="white"):
        super().__init__(color)
        self.base   = base
        self.height = height

    def area(self):   # overrides Shape.area()
        return 0.5 * self.base * self.height


shapes = [
    Circle(7, "red"),
    Rectangle(5, 3, "blue"),
    Triangle(6, 4, "green"),
]

for shape in shapes:
    shape.describe()

# The describe() method works for ALL shapes because area() is overridden
```

---

## Inheritance in a Banking System

This is the kind of design you'll do in LLD:

```python
class BankAccount:
    """Base account — common behavior for all account types."""

    def __init__(self, owner, account_number, balance=0):
        self.owner          = owner
        self.account_number = account_number
        self._balance       = balance   # protected for subclass access
        self._transactions  = []

    def deposit(self, amount):
        if amount <= 0:
            print("Invalid amount")
            return
        self._balance += amount
        self._record(f"Deposit +${amount}")
        print(f"Deposited ${amount}. Balance: ${self._balance}")

    def withdraw(self, amount):
        if amount > self._balance:
            print("Insufficient funds")
            return False
        self._balance -= amount
        self._record(f"Withdrawal -${amount}")
        print(f"Withdrew ${amount}. Balance: ${self._balance}")
        return True

    def get_balance(self):
        return self._balance

    def _record(self, event):
        self._transactions.append(event)

    def show_info(self):
        print(f"[{type(self).__name__}] {self.owner} | #{self.account_number} | ${self._balance}")


class SavingsAccount(BankAccount):
    """Savings: has interest rate, minimum balance requirement."""

    def __init__(self, owner, account_number, balance=0, interest_rate=0.05):
        super().__init__(owner, account_number, balance)
        self.interest_rate = interest_rate
        self.MIN_BALANCE   = 1000

    def withdraw(self, amount):
        if self._balance - amount < self.MIN_BALANCE:
            print(f"Cannot withdraw: must maintain ${self.MIN_BALANCE} minimum balance")
            return False
        return super().withdraw(amount)   # call parent's withdraw

    def apply_interest(self):
        interest = self._balance * self.interest_rate
        self._balance += interest
        self._record(f"Interest +${interest:.2f}")
        print(f"Interest applied: +${interest:.2f}. Balance: ${self._balance:.2f}")


class CheckingAccount(BankAccount):
    """Checking: overdraft protection up to a limit."""

    def __init__(self, owner, account_number, balance=0, overdraft_limit=500):
        super().__init__(owner, account_number, balance)
        self.overdraft_limit = overdraft_limit

    def withdraw(self, amount):
        if amount > self._balance + self.overdraft_limit:
            print(f"Exceeds overdraft limit of ${self.overdraft_limit}")
            return False
        self._balance -= amount
        self._record(f"Withdrawal -${amount}")
        if self._balance < 0:
            print(f"Withdrew ${amount}. Balance: ${self._balance} (overdraft)")
        else:
            print(f"Withdrew ${amount}. Balance: ${self._balance}")
        return True


# Usage
savings  = SavingsAccount("Alice", "SAV001", 5000)
checking = CheckingAccount("Bob", "CHK001", 200, overdraft_limit=300)

savings.deposit(1000)
savings.withdraw(4500)    # blocked: minimum balance
savings.withdraw(2000)    # OK
savings.apply_interest()
savings.show_info()

print()
checking.deposit(200)
checking.withdraw(400)    # overdraft
checking.withdraw(500)    # exceeds limit
checking.show_info()
```

---

## Checking Inheritance Relationships

```python
print(isinstance(rex, Dog))      # True
print(isinstance(rex, Animal))   # True! — Dog is a subtype of Animal
print(isinstance(rex, Cat))      # False

print(issubclass(Dog, Animal))   # True
print(issubclass(Cat, Animal))   # True
print(issubclass(Dog, Cat))      # False
```

---

## Key Takeaways

| Concept | Explanation |
|---------|-------------|
| Inheritance | Child class gets all parent attrs + methods |
| `super()` | Call parent's version of a method |
| Override | Redefine a parent method in child to change behavior |
| `isinstance(obj, Class)` | Checks if obj is an instance of Class or its subclass |
| `issubclass(A, B)` | Checks if A is a subclass of B |

**Golden rule:** Use inheritance when you have a genuine **"is-a"** relationship. Don't use it just to reuse code — that's what composition (Day 11) is for.

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase1_OOP_Fundamentals/Day05_Inheritance
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 6: Multiple Inheritance & MRO** — What happens when a class inherits from two parents? How does Python decide which method to use? The Method Resolution Order (MRO) explained.
