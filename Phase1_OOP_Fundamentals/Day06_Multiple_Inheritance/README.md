# Day 6: Multiple Inheritance & MRO

## Learning Objectives
By end of today you will:
- Understand multiple inheritance (inheriting from 2+ parents)
- Know what the Diamond Problem is
- Understand Python's Method Resolution Order (MRO)
- Use `super()` correctly in multiple inheritance
- Know when multiple inheritance is useful vs dangerous

---

## Multiple Inheritance Basics

In Python, a class can inherit from **multiple parent classes**:

```python
class A:
    def hello(self):
        print("Hello from A")

class B:
    def world(self):
        print("World from B")

class C(A, B):   # inherits from BOTH A and B
    pass

c = C()
c.hello()   # Hello from A  ← from A
c.world()   # World from B  ← from B
```

---

## A Real-World Example

```python
class Flyable:
    def fly(self):
        print(f"{self.name} is flying!")

    def altitude(self):
        print(f"{self.name} cruising at 30,000 ft")


class Swimmable:
    def swim(self):
        print(f"{self.name} is swimming!")

    def dive(self):
        print(f"{self.name} diving deep!")


class Duck(Flyable, Swimmable):
    def __init__(self, name):
        self.name = name

    def quack(self):
        print(f"{self.name}: Quack!")


donald = Duck("Donald")
donald.fly()      # Donald is flying!
donald.swim()     # Donald is swimming!
donald.quack()    # Donald: Quack!
donald.dive()     # Donald diving deep!
```

---

## The Diamond Problem

The "diamond problem" happens when two parents share a common ancestor, and the child inherits from both parents:

```python
#        Base
#       /    \
#      A      B
#       \    /
#          C
```

Which `method` does C get — from A, B, or Base?

```python
class Base:
    def greet(self):
        print("Hello from Base")

class A(Base):
    def greet(self):
        print("Hello from A")

class B(Base):
    def greet(self):
        print("Hello from B")

class C(A, B):
    pass

c = C()
c.greet()   # Hello from A — but why A and not B?
```

Python solves this with the **MRO (Method Resolution Order)**.

---

## Method Resolution Order (MRO)

Python uses the **C3 Linearization algorithm** to determine the order in which classes are searched for a method.

You can view the MRO:

```python
print(C.__mro__)
# (<class 'C'>, <class 'A'>, <class 'B'>, <class 'Base'>, <class 'object'>)

# Or more readable:
print([cls.__name__ for cls in C.__mro__])
# ['C', 'A', 'B', 'Base', 'object']
```

**Python searches left to right, depth first, but respects the inheritance order.**

When you call `c.greet()`:
1. Check `C` — no `greet` → move on
2. Check `A` — has `greet` → **found! Use this one.**

```python
class C(A, B):    # A is checked before B
    pass

class D(B, A):    # B is checked before A
    pass

c = C()
d = D()
c.greet()   # Hello from A
d.greet()   # Hello from B
```

---

## `super()` in Multiple Inheritance

`super()` doesn't just call the *parent* — it calls the **next class in the MRO**. This is critical for multiple inheritance to work correctly:

```python
class Base:
    def __init__(self):
        print("Base.__init__")
        super().__init__()   # calls object.__init__()

class A(Base):
    def __init__(self):
        print("A.__init__")
        super().__init__()   # calls Base.__init__ (per MRO)

class B(Base):
    def __init__(self):
        print("B.__init__")
        super().__init__()   # calls Base.__init__ (per MRO)

class C(A, B):
    def __init__(self):
        print("C.__init__")
        super().__init__()   # calls A.__init__ (per MRO)


c = C()
# Output:
# C.__init__
# A.__init__
# B.__init__      ← notice: B also gets called, not skipped!
# Base.__init__
```

With `super()`, every class in the chain gets initialized exactly once, even in a diamond.

---

## Mixin Pattern — Best Use of Multiple Inheritance

**Mixins** are small classes designed to be "mixed into" other classes. They add specific functionality without being a full standalone class.

```python
class JSONMixin:
    """Adds JSON serialization to any class."""
    def to_json(self):
        import json
        return json.dumps(self.__dict__, indent=2)

    @classmethod
    def from_json(cls, json_string):
        import json
        data = json.loads(json_string)
        obj = cls.__new__(cls)
        obj.__dict__.update(data)
        return obj


class LogMixin:
    """Adds logging to any class."""
    def log(self, message):
        print(f"[{type(self).__name__}] {message}")


class ValidateMixin:
    """Adds basic validation."""
    def validate(self):
        for key, value in self.__dict__.items():
            if value is None:
                raise ValueError(f"Field '{key}' cannot be None")
        return True


class User(JSONMixin, LogMixin, ValidateMixin):
    def __init__(self, name, email, age):
        self.name  = name
        self.email = email
        self.age   = age

    def save(self):
        self.validate()
        self.log(f"Saving user: {self.name}")
        print(f"User {self.name} saved!")


u = User("Alice", "alice@example.com", 30)
u.save()
print(u.to_json())

# Mixins can be used with any class
class Product(JSONMixin, LogMixin):
    def __init__(self, name, price):
        self.name  = name
        self.price = price

p = Product("Laptop", 999)
p.log("Product created")
print(p.to_json())
```

---

## Checking Multiple Inheritance

```python
print(Duck.__mro__)
print(isinstance(donald, Flyable))   # True
print(isinstance(donald, Swimmable)) # True
print(isinstance(donald, Duck))      # True
```

---

## When to Use Multiple Inheritance

**Use it:** For **Mixin** classes that add orthogonal behavior (logging, serialization, validation)

**Avoid it:** For modeling complex "is-a" hierarchies with multiple concrete parents — it creates confusing, hard-to-maintain code

**Rule of thumb:**
- At most ONE concrete parent class
- Any additional parents should be abstract Mixins

---

## Key Takeaways

1. Python supports multiple inheritance: `class C(A, B)`
2. Python uses **MRO** (C3 Linearization) to determine method lookup order
3. `super()` follows the MRO — it's "next in line", not just "parent"
4. **Mixin** pattern = small reusable classes that add behavior (not full classes)
5. View MRO with `ClassName.__mro__` or `ClassName.mro()`

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase1_OOP_Fundamentals/Day06_Multiple_Inheritance
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 7: Polymorphism & Duck Typing** — How to write code that works with many different types through a shared interface — the core of flexible system design.
