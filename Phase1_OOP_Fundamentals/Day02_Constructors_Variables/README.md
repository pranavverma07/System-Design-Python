# Day 2: Constructors & Variables

## Learning Objectives
By end of today you will:
- Use `__init__` to properly initialize objects at creation time
- Deeply understand what `self` really is
- Know the difference between **instance variables** and **class variables**
- Understand when each type of variable is appropriate

---

## The Problem with Day 1's Approach

In Day 1, we added attributes manually after creating objects:
```python
account = BankAccount()
account.owner   = "Alice"    # set after creation
account.balance = 5000       # set after creation
```

Problems:
1. You can forget to set an attribute → `AttributeError` later
2. Every developer needs to know exactly which attributes exist
3. No default values
4. No validation at creation time

**Solution: The Constructor — `__init__`**

---

## The `__init__` Method

`__init__` (pronounced "dunder init") is a **special method** Python calls automatically when you create an object. It runs *immediately* after the object is created.

```python
class BankAccount:

    def __init__(self, owner, balance):
        self.owner   = owner      # set at creation time
        self.balance = balance

    def show_info(self):
        print(f"Owner: {self.owner} | Balance: ${self.balance}")


# Now creation is clean and required
account1 = BankAccount("Alice", 5000)
account2 = BankAccount("Bob", 3200)

account1.show_info()   # Owner: Alice | Balance: $5000
account2.show_info()   # Owner: Bob | Balance: $3200
```

You can't create a `BankAccount` without providing `owner` and `balance` now — Python enforces it.

---

## Default Parameter Values in `__init__`

Just like regular functions, `__init__` can have default values:

```python
class BankAccount:

    def __init__(self, owner, balance=0, account_type="savings"):
        self.owner        = owner
        self.balance      = balance
        self.account_type = account_type

    def show_info(self):
        print(f"[{self.account_type.upper()}] {self.owner}: ${self.balance}")


# All three are valid:
acc1 = BankAccount("Alice")                          # balance=0, type=savings
acc2 = BankAccount("Bob", 5000)                      # type=savings
acc3 = BankAccount("Charlie", 10000, "checking")     # all explicit

acc1.show_info()   # [SAVINGS] Alice: $0
acc2.show_info()   # [SAVINGS] Bob: $5000
acc3.show_info()   # [CHECKING] Charlie: $10000
```

---

## `self` — Deep Dive

`self` is not a keyword — it's a convention. Python passes it automatically.

When you write:
```python
account = BankAccount("Alice", 5000)
```

Python does this internally:
```python
account = BankAccount.__new__(BankAccount)   # 1. Create empty object
BankAccount.__init__(account, "Alice", 5000) # 2. Call __init__ with account as self
```

So inside `__init__`, `self.owner = owner` means:
> "On *this specific object* that was just created, store the value of `owner` as an attribute called `owner`."

You can prove `self` is just the object:
```python
class Demo:
    def __init__(this_object, value):  # 'this_object' instead of 'self' — works but NEVER do this
        this_object.value = value

d = Demo(42)
print(d.value)   # 42
```

---

## Instance Variables

**Instance variables** belong to a *specific object*. Each object has its own copy.

```python
class Counter:

    def __init__(self, name):
        self.name  = name
        self.count = 0       # each Counter starts at 0

    def increment(self):
        self.count += 1

    def show(self):
        print(f"{self.name}: {self.count}")


c1 = Counter("Counter A")
c2 = Counter("Counter B")

c1.increment()
c1.increment()
c2.increment()

c1.show()   # Counter A: 2
c2.show()   # Counter B: 1  ← completely independent
```

Every time you do `self.something = value` inside `__init__` or any method, you're creating an **instance variable**.

---

## Class Variables

**Class variables** are defined directly inside the class body (not inside any method). They are **shared by ALL objects** of that class.

```python
class BankAccount:

    bank_name    = "Python National Bank"   # class variable — shared
    interest_rate = 0.05                    # class variable — shared

    def __init__(self, owner, balance):
        self.owner   = owner    # instance variable
        self.balance = balance  # instance variable

    def show_info(self):
        print(f"Bank: {BankAccount.bank_name}")
        print(f"Owner: {self.owner} | Balance: ${self.balance}")
        print(f"Interest Rate: {BankAccount.interest_rate * 100}%")


acc1 = BankAccount("Alice", 5000)
acc2 = BankAccount("Bob", 3200)

acc1.show_info()
print("---")
acc2.show_info()
```

Changing a class variable affects **all objects**:
```python
BankAccount.interest_rate = 0.07   # rate hike!

print(acc1.interest_rate)  # 0.07
print(acc2.interest_rate)  # 0.07 — both updated
```

---

## Instance vs Class Variables — The Critical Distinction

This is where many beginners get confused. Pay close attention:

```python
class Dog:

    species = "Canis lupus familiaris"   # class variable

    def __init__(self, name, breed):
        self.name  = name    # instance variable
        self.breed = breed   # instance variable


rex  = Dog("Rex", "German Shepherd")
luna = Dog("Luna", "Labrador")

# Accessing class variable — same for all
print(rex.species)    # Canis lupus familiaris
print(luna.species)   # Canis lupus familiaris

# Accessing instance variables — different per object
print(rex.name)       # Rex
print(luna.name)      # Luna
```

### The Trap: Setting an "instance" copy of a class variable

```python
class Dog:
    tricks = 0   # class variable: counts total tricks learned

    def __init__(self, name):
        self.name = name

    def learn_trick(self):
        Dog.tricks += 1   # modify CLASS variable
        print(f"{self.name} learned trick #{Dog.tricks}")


rex  = Dog("Rex")
luna = Dog("Luna")

rex.learn_trick()    # Rex learned trick #1
luna.learn_trick()   # Luna learned trick #2
rex.learn_trick()    # Rex learned trick #3

print(Dog.tricks)    # 3 — shared across all dogs
```

But if you accidentally write `self.tricks += 1` instead of `Dog.tricks += 1`, Python creates an **instance variable** that shadows the class variable — a very common bug.

---

## Practical Example: Tracking Object Count

A common use of class variables is counting how many objects have been created:

```python
class Employee:

    company    = "Acme Corp"
    emp_count  = 0           # class variable

    def __init__(self, name, role, salary):
        self.name   = name
        self.role   = role
        self.salary = salary
        Employee.emp_count += 1   # increment on each creation

    def show(self):
        print(f"{self.name} ({self.role}) — ${self.salary}")

    @staticmethod  # we'll cover this in Day 3
    def headcount():
        print(f"Total employees at {Employee.company}: {Employee.emp_count}")


e1 = Employee("Alice", "Engineer", 90000)
e2 = Employee("Bob", "Manager", 110000)
e3 = Employee("Charlie", "Designer", 80000)

e1.show()
e2.show()
Employee.headcount()   # Total employees at Acme Corp: 3
```

---

## Key Takeaways

| Concept | Definition | Scope |
|---------|-----------|-------|
| `__init__` | Constructor — called at object creation | Per-object |
| Instance variable | `self.x = value` inside any method | Belongs to one object |
| Class variable | `x = value` directly in class body | Shared by all objects |

**Rules of thumb:**
- Use **instance variables** for data that differs per object (name, balance, speed)
- Use **class variables** for data shared by all objects (company name, species, count)

---

## Common Mistakes

```python
# Mistake 1: Modifying mutable class variable via self
class Team:
    members = []   # Dangerous! Shared list

    def add_member(self, name):
        self.members.append(name)   # modifies the shared list!

t1 = Team()
t2 = Team()
t1.add_member("Alice")
print(t2.members)   # ["Alice"] — unexpected! t2 also sees Alice

# Fix: Initialize the list in __init__
class Team:
    def __init__(self):
        self.members = []   # each Team gets its own list

    def add_member(self, name):
        self.members.append(name)


# Mistake 2: Forgetting self. for instance variables
class Person:
    def __init__(self, name):
        name = name   # This is a local variable, NOT stored on the object!

    def greet(self):
        print(self.name)   # AttributeError!

# Fix: always use self.
class Person:
    def __init__(self, name):
        self.name = name   # stored on the object
```

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase1_OOP_Fundamentals/Day02_Constructors_Variables
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 3: Instance, Class & Static Methods** — Beyond `__init__`, there are three types of methods. You'll learn when to use each and why the distinction matters.
