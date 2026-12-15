# Day 7: Polymorphism & Duck Typing

## Learning Objectives
By end of today you will:
- Understand what polymorphism means
- Write code that works with many different types via a shared interface
- Understand Python's "duck typing" philosophy
- Distinguish operator overloading from method polymorphism
- See how polymorphism makes system design flexible

---

## What is Polymorphism?

**Polymorphism** = "many forms". The same operation behaves differently depending on the object it's applied to.

Real-world analogy: The `+` button on a calculator does:
- `3 + 4` = `7` (addition)
- `"hello" + " world"` = `"hello world"` (concatenation)

Same operation, different behavior based on type. That's polymorphism.

---

## Method Polymorphism (Same Method Name, Different Behavior)

```python
class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        raise NotImplementedError("Subclasses must implement speak()")


class Dog(Animal):
    def speak(self):
        return f"{self.name}: Woof!"


class Cat(Animal):
    def speak(self):
        return f"{self.name}: Meow!"


class Duck(Animal):
    def speak(self):
        return f"{self.name}: Quack!"


# The POWER: write ONE function that works with ANY animal
def make_noise(animal):
    print(animal.speak())


animals = [Dog("Rex"), Cat("Luna"), Duck("Donald"), Dog("Buddy")]

for animal in animals:
    make_noise(animal)   # each animal speaks in its own way

# Output:
# Rex: Woof!
# Luna: Meow!
# Donald: Quack!
# Buddy: Woof!
```

The `make_noise` function doesn't care what type `animal` is — it just calls `.speak()`. This is the power of polymorphism in system design.

---

## Duck Typing

Python's approach to polymorphism. The name comes from:
> *"If it walks like a duck and quacks like a duck, it's a duck."*

In Python, you don't need a formal inheritance relationship. If an object has the method you're calling, it works:

```python
class Dog:
    def speak(self):
        return "Woof!"

class Robot:
    def speak(self):
        return "BEEP BOOP"

class Human:
    def speak(self):
        return "Hello there!"

# None of these inherit from each other!
# But they all work in make_noise() because they all have speak()

def make_noise(thing):
    print(thing.speak())

make_noise(Dog())    # Woof!
make_noise(Robot())  # BEEP BOOP
make_noise(Human())  # Hello there!
```

Python checks for the method at runtime, not compile-time. **This is more flexible than Java/C++ style polymorphism.**

---

## Polymorphism in Practice: Payment System

Here's how polymorphism looks in a real system design:

```python
class PaymentMethod:
    def pay(self, amount):
        raise NotImplementedError

    def refund(self, amount):
        raise NotImplementedError

    def get_name(self):
        return type(self).__name__


class CreditCard(PaymentMethod):
    def __init__(self, card_number, holder):
        self.card_number = f"****{card_number[-4:]}"
        self.holder      = holder

    def pay(self, amount):
        print(f"Credit Card ({self.card_number}): Charged ${amount:.2f} to {self.holder}")
        return True

    def refund(self, amount):
        print(f"Credit Card: Refunded ${amount:.2f} to {self.card_number}")


class PayPal(PaymentMethod):
    def __init__(self, email):
        self.email = email

    def pay(self, amount):
        print(f"PayPal ({self.email}): Sent ${amount:.2f}")
        return True

    def refund(self, amount):
        print(f"PayPal: Refunded ${amount:.2f} to {self.email}")


class CryptoCoin(PaymentMethod):
    def __init__(self, wallet_address, coin="BTC"):
        self.wallet  = wallet_address
        self.coin    = coin

    def pay(self, amount):
        print(f"Crypto ({self.coin}): Sent ${amount:.2f} to {self.wallet[:8]}...")
        return True

    def refund(self, amount):
        print(f"Crypto: Refund initiated for ${amount:.2f}")


class CheckoutSystem:
    def process_order(self, payment_method, amount):
        print(f"\nProcessing order: ${amount:.2f}")
        if payment_method.pay(amount):
            print("Order complete!")
        else:
            print("Payment failed")

    def process_refund(self, payment_method, amount):
        print(f"\nProcessing refund: ${amount:.2f}")
        payment_method.refund(amount)


checkout = CheckoutSystem()

payments = [
    CreditCard("1234567812345678", "Alice"),
    PayPal("bob@email.com"),
    CryptoCoin("bc1qar0srrr7xfkvy5l643lydnw9re59gtzzwf5mdq"),
]

for payment in payments:
    checkout.process_order(payment, 99.99)

checkout.process_refund(payments[0], 99.99)
```

Adding a new payment method (e.g., `BankTransfer`) requires **zero changes** to `CheckoutSystem`. That's the design win.

---

## Operator Overloading via Magic Methods

Polymorphism also applies to operators (`+`, `-`, `<`, `==`, etc.) through magic methods (more on Day 9):

```python
class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar):
        return Vector(self.x * scalar, self.y * scalar)

    def __eq__(self, other):
        return self.x == other.x and self.y == other.y

    def __str__(self):
        return f"Vector({self.x}, {self.y})"


v1 = Vector(1, 2)
v2 = Vector(3, 4)

print(v1 + v2)    # Vector(4, 6)
print(v2 - v1)    # Vector(2, 2)
print(v1 * 3)     # Vector(3, 6)
print(v1 == Vector(1, 2))  # True
```

---

## Polymorphism with Built-in Functions

Python's built-ins use polymorphism:

```python
# len() works on anything with __len__
print(len([1, 2, 3]))      # 3
print(len("hello"))        # 5
print(len({"a": 1}))       # 1

# str() works on anything with __str__
print(str(42))             # "42"
print(str([1, 2]))         # "[1, 2]"
print(str(Vector(1, 2)))   # "Vector(1, 2)"  ← your custom __str__!

# sorted() works on anything with __lt__
class Student:
    def __init__(self, name, gpa):
        self.name = name
        self.gpa  = gpa
    def __lt__(self, other):
        return self.gpa < other.gpa
    def __repr__(self):
        return f"{self.name}({self.gpa})"

students = [Student("Bob", 3.2), Student("Alice", 3.9), Student("Charlie", 2.8)]
print(sorted(students))    # [Charlie(2.8), Bob(3.2), Alice(3.9)]
```

---

## Key Takeaways

1. **Polymorphism** = same interface, different behavior per type
2. In Python, polymorphism is achieved through:
   - Method overriding (subclass redefines parent method)
   - Duck typing (if it has the method, it works)
   - Operator overloading (`__add__`, `__eq__`, etc.)
3. **Duck typing** = Python doesn't require formal inheritance for polymorphism
4. Polymorphism makes code **open for extension, closed for modification** (you'll revisit this in SOLID, Day 12)
5. `isinstance()` is sometimes needed, but overusing it defeats polymorphism

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase1_OOP_Fundamentals/Day07_Polymorphism
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 8: Abstract Classes & Interfaces** — How to formally define an interface that subclasses MUST implement, using Python's `ABC` and `@abstractmethod`.
