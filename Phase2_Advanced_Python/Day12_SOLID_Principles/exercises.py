"""
Day 12 Exercises: SOLID Principles
=====================================
Each exercise gives you VIOLATING code.
Your job: identify which SOLID principle(s) are violated and refactor.
"""

from abc import ABC, abstractmethod


# =============================================================================
# Exercise 1: Fix SRP Violation (Easy)
# =============================================================================
# This class violates SRP. Identify what's wrong and refactor it.

class OrderProcessor:
    def __init__(self):
        self.orders = []

    def place_order(self, item, qty, price):
        order = {"item": item, "qty": qty, "price": price, "total": qty * price}
        self.orders.append(order)
        print(f"Order placed: {item} x{qty} = ${qty * price:.2f}")
        return order

    def calculate_tax(self, amount, tax_rate=0.18):   # tax logic here?
        return amount * tax_rate

    def send_confirmation_email(self, order):         # email logic here?
        print(f"Email sent: Your order for {order['item']} is confirmed!")

    def save_to_database(self, order):               # DB logic here?
        print(f"DB: INSERT INTO orders VALUES ({order['item']}, {order['total']})")

    def generate_invoice(self, order):               # invoice logic here?
        print(f"INVOICE: {order['item']} | Qty: {order['qty']} | Total: ${order['total']}")


# Refactored code here:
# Each responsibility → its own class
# OrderService should coordinate them via composition (Dependency Inversion!)


# =============================================================================
# Exercise 2: Fix OCP Violation (Medium)
# =============================================================================
# This violates OCP — adding a new animal requires modifying sound_of():

def sound_of(animal_type):
    if animal_type == "dog":
        return "Woof!"
    elif animal_type == "cat":
        return "Meow!"
    elif animal_type == "duck":
        return "Quack!"
    # Adding "cow" requires editing this function!

# Refactor so that adding "cow", "lion", "parrot" requires ZERO changes
# to the core sound logic — just a new class.

# --- Your code here ---


# =============================================================================
# Exercise 3: Fix LSP Violation (Medium)
# =============================================================================
# This violates LSP — ReadOnlyFile can't do what File promises:

class File:
    def read(self): return "file contents"
    def write(self, data): print(f"Writing: {data}")
    def delete(self): print("File deleted")

class ReadOnlyFile(File):
    def write(self, data):
        raise PermissionError("This file is read-only!")   # breaks LSP!

    def delete(self):
        raise PermissionError("Cannot delete read-only file!")  # breaks LSP!

# Fix: redesign the hierarchy so ReadOnlyFile IS-A proper subtype.
# Hint: split the interface, use ISP + LSP together.

# --- Your code here ---


# =============================================================================
# Exercise 4: Fix ISP + DIP Violations (Hard)
# =============================================================================
# This interface is too fat (ISP violation).
# Also UserManager is tightly coupled to specific implementations (DIP violation).

class WorkerInterface(ABC):
    @abstractmethod
    def work(self): pass

    @abstractmethod
    def eat(self): pass

    @abstractmethod
    def sleep(self): pass

    @abstractmethod
    def attend_meeting(self): pass  # robots don't attend meetings!


class HumanWorker(WorkerInterface):
    def work(self): print("Human working")
    def eat(self): print("Human eating")
    def sleep(self): print("Human sleeping")
    def attend_meeting(self): print("Human in meeting")

class RobotWorker(WorkerInterface):
    def work(self): print("Robot working 24/7")
    def eat(self): raise NotImplementedError("Robots don't eat!")    # ISP violation!
    def sleep(self): raise NotImplementedError("Robots don't sleep!")  # ISP violation!
    def attend_meeting(self): raise NotImplementedError("Robots in meetings?!")  # ISP violation!

class UserManager:
    def __init__(self):
        self.db = None  # no injection — DIP violation
        # imagine: self.db = MySQLDatabase() hardcoded

    def manage_workers(self, workers):
        for w in workers:
            w.work()

# Fix:
# 1. Split WorkerInterface into smaller interfaces (ISP)
# 2. Make UserManager accept injected dependencies (DIP)

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

class TaxCalculator:
    def calculate(self, amount, tax_rate=0.18):
        return amount * tax_rate

class EmailService:
    def send_confirmation(self, order):
        print(f"Email sent: {order['item']} order confirmed!")

class OrderRepository:
    def save(self, order):
        print(f"DB: Saved order for {order['item']} (${order['total']:.2f})")

class InvoiceGenerator:
    def generate(self, order):
        print(f"INVOICE: {order['item']} | Qty: {order['qty']} | Total: ${order['total']:.2f}")

class OrderService:
    def __init__(self, repo, email_service, tax_calc, invoice_gen):
        self._repo    = repo
        self._email   = email_service
        self._tax     = tax_calc
        self._invoice = invoice_gen

    def place_order(self, item, qty, price):
        subtotal = qty * price
        tax      = self._tax.calculate(subtotal)
        total    = subtotal + tax
        order    = {"item": item, "qty": qty, "price": price, "total": total}
        self._repo.save(order)
        self._email.send_confirmation(order)
        self._invoice.generate(order)
        return order


service = OrderService(
    OrderRepository(),
    EmailService(),
    TaxCalculator(),
    InvoiceGenerator()
)
service.place_order("Laptop", 2, 999.99)
"""

"""
# ---- Solution 2 ----

class Animal(ABC):
    @abstractmethod
    def sound(self): pass

class Dog(Animal):
    def sound(self): return "Woof!"

class Cat(Animal):
    def sound(self): return "Meow!"

class Duck(Animal):
    def sound(self): return "Quack!"

class Cow(Animal):      # NEW — no existing code changed
    def sound(self): return "Moo!"

def sound_of(animal: Animal):   # depends on abstraction
    return animal.sound()

animals = [Dog(), Cat(), Duck(), Cow()]
for animal in animals:
    print(sound_of(animal))
"""

"""
# ---- Solution 3 (ISP + LSP) ----

class Readable(ABC):
    @abstractmethod
    def read(self): pass

class Writeable(ABC):
    @abstractmethod
    def write(self, data): pass

class Deletable(ABC):
    @abstractmethod
    def delete(self): pass


class RegularFile(Readable, Writeable, Deletable):
    def read(self): return "file contents"
    def write(self, data): print(f"Writing: {data}")
    def delete(self): print("File deleted")


class ReadOnlyFile(Readable):   # only implements what it supports — LSP satisfied!
    def read(self): return "read-only contents"


def read_content(file: Readable):   # works for both
    print(file.read())


read_content(RegularFile())   # OK
read_content(ReadOnlyFile())  # OK — no surprises!
"""

"""
# ---- Solution 4 ----

class Workable(ABC):
    @abstractmethod
    def work(self): pass

class Eatable(ABC):
    @abstractmethod
    def eat(self): pass

class Sleepable(ABC):
    @abstractmethod
    def sleep(self): pass

class MeetingAttendable(ABC):
    @abstractmethod
    def attend_meeting(self): pass


class HumanWorker(Workable, Eatable, Sleepable, MeetingAttendable):
    def work(self): print("Human working")
    def eat(self): print("Human eating")
    def sleep(self): print("Human sleeping")
    def attend_meeting(self): print("Human in meeting")

class RobotWorker(Workable):   # only Workable — no forced NotImplementedError
    def work(self): print("Robot working 24/7")


class WorkerDatabase(ABC):
    @abstractmethod
    def save_worker(self, worker_name): pass

class InMemoryWorkerDB(WorkerDatabase):
    def save_worker(self, name): print(f"Saved worker: {name}")


class WorkerManager:
    def __init__(self, worker_db: WorkerDatabase):   # injected — DIP
        self._db = worker_db

    def assign_work(self, workers: list[Workable]):
        for w in workers:
            w.work()

    def register(self, name):
        self._db.save_worker(name)


manager = WorkerManager(InMemoryWorkerDB())
manager.register("Alice")
manager.assign_work([HumanWorker(), RobotWorker()])
"""
