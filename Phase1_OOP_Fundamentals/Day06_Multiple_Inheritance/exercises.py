"""
Day 6 Exercises: Multiple Inheritance & MRO
=============================================
Focus on Mixins and understanding MRO before writing each class.
Print the MRO of your combined classes to verify the order.
"""


# =============================================================================
# Exercise 1: Mixin Practice (Easy)
# =============================================================================
# Create these standalone Mixins:
#   TimestampMixin:
#     created_at(self)  → returns a timestamp string "2024-01-01 12:00:00" (fake it)
#     updated_at(self)  → same idea
#
#   ReprMixin:
#     __repr__(self)    → returns "ClassName(attr1=val1, attr2=val2, ...)"
#                          using self.__dict__
#
#   CompareMixin:
#     __eq__(self, other)  → compares self.__dict__ == other.__dict__
#
# Then create a `Product` class that uses all three:
#   Product(ReprMixin, TimestampMixin, CompareMixin)
#   __init__(self, name, price, category)
#
# Create two identical products and one different one.
# Test __repr__, created_at, and ==.
# Print Product.__mro__

# --- Your code here ---


# =============================================================================
# Exercise 2: Device Capabilities (Medium)
# =============================================================================
# Create capability mixins and combine them:
#
#   Bluetooth:
#     connect_bluetooth(self, device)  → prints connection msg
#     disconnect_bluetooth(self)       → prints disconnection msg
#
#   WiFi:
#     connect_wifi(self, network)      → prints connection msg
#     disconnect_wifi(self)            → prints disconnection msg
#
#   Camera:
#     take_photo(self)                 → prints "Captured photo"
#     record_video(self, seconds)      → prints "Recording Xs video"
#
#   GPS:
#     get_location(self)               → returns fake "lat=12.34, lon=56.78"
#     navigate_to(self, destination)   → prints navigation msg
#
# Build these device classes using the mixins:
#   Smartphone(Bluetooth, WiFi, Camera, GPS)
#   Tablet(Bluetooth, WiFi, Camera)
#   SmartWatch(Bluetooth, GPS)
#
# Each device has: __init__(self, brand, model)
# Each device has: describe(self) → prints brand, model, and lists capabilities
#
# Print the MRO of each device class.

# --- Your code here ---


# =============================================================================
# Exercise 3: Employee with Mixin Features (Medium)
# =============================================================================
# Create this system:
#
#   SerializableMixin:
#     to_dict(self)          → returns self.__dict__ as a dict
#     to_csv_row(self)       → returns comma-separated values string
#
#   AuditMixin:
#     _audit_log = []  (class variable shared across all instances)
#     record_action(self, action) → appends "{type(self).__name__}: action" to _audit_log
#     get_audit_log()             → CLASS METHOD: prints all logged actions
#
#   ValidateMixin:
#     validate(self)  → checks that no attribute is None or empty string
#                       returns True if valid, raises ValueError if not
#
#   Employee(SerializableMixin, AuditMixin, ValidateMixin)
#     __init__(self, name, role, salary)
#     promote(self, new_role)     → changes role, records action in audit log
#     give_raise(self, amount)    → changes salary, records action
#     show(self)                  → prints info
#
# Create 2 employees. Promote one. Give a raise to both.
# Print audit log. Print CSV rows for all.

# --- Your code here ---


# =============================================================================
# Exercise 4: Understand MRO (Hard — No Coding, Pure Analysis)
# =============================================================================
# For each class hierarchy below, predict the MRO and what each method call prints.
# Then verify by running the code.

class X:
    def method(self):
        print("X.method")

class Y(X):
    def method(self):
        print("Y.method")
        super().method()

class Z(X):
    def method(self):
        print("Z.method")
        super().method()

class W(Y, Z):
    def method(self):
        print("W.method")
        super().method()


# Predict the output of the following before running:
# print([c.__name__ for c in W.__mro__])
# w = W()
# w.method()

# Your prediction here (as a comment):
# MRO:     ?
# Output:  ?

# Now run it and check if you were right!
print("=== MRO Exercise ===")
print([c.__name__ for c in W.__mro__])
w = W()
w.method()


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

class TimestampMixin:
    def created_at(self):
        return "2024-01-01 09:00:00"

    def updated_at(self):
        return "2024-06-11 14:30:00"

class ReprMixin:
    def __repr__(self):
        attrs = ", ".join(f"{k}={v!r}" for k, v in self.__dict__.items())
        return f"{type(self).__name__}({attrs})"

class CompareMixin:
    def __eq__(self, other):
        return type(self) == type(other) and self.__dict__ == other.__dict__


class Product(ReprMixin, TimestampMixin, CompareMixin):
    def __init__(self, name, price, category):
        self.name     = name
        self.price    = price
        self.category = category


p1 = Product("Laptop", 999, "Electronics")
p2 = Product("Laptop", 999, "Electronics")
p3 = Product("Mouse",  29,  "Electronics")

print(repr(p1))
print(f"p1 == p2: {p1 == p2}")  # True
print(f"p1 == p3: {p1 == p3}")  # False
print(f"Created: {p1.created_at()}")
print([c.__name__ for c in Product.__mro__])
"""

"""
# ---- Solution 2 ----

class Bluetooth:
    def connect_bluetooth(self, device):
        print(f"{self.brand} {self.model}: Connected to {device} via Bluetooth")
    def disconnect_bluetooth(self):
        print(f"{self.brand} {self.model}: Bluetooth disconnected")

class WiFi:
    def connect_wifi(self, network):
        print(f"{self.brand} {self.model}: Connected to '{network}' WiFi")
    def disconnect_wifi(self):
        print(f"{self.brand} {self.model}: WiFi disconnected")

class Camera:
    def take_photo(self):
        print(f"{self.brand} {self.model}: Photo captured!")
    def record_video(self, seconds):
        print(f"{self.brand} {self.model}: Recording {seconds}s video")

class GPS:
    def get_location(self):
        return "lat=12.34, lon=56.78"
    def navigate_to(self, destination):
        print(f"{self.brand} {self.model}: Navigating to {destination}")


class Smartphone(Bluetooth, WiFi, Camera, GPS):
    def __init__(self, brand, model):
        self.brand = brand
        self.model = model

class Tablet(Bluetooth, WiFi, Camera):
    def __init__(self, brand, model):
        self.brand = brand
        self.model = model

class SmartWatch(Bluetooth, GPS):
    def __init__(self, brand, model):
        self.brand = brand
        self.model = model


phone = Smartphone("Apple", "iPhone 15")
phone.connect_wifi("HomeNetwork")
phone.take_photo()
phone.navigate_to("Times Square")

watch = SmartWatch("Samsung", "Galaxy Watch")
watch.connect_bluetooth("iPhone 15")
print(watch.get_location())

print([c.__name__ for c in Smartphone.__mro__])
"""

"""
# ---- Solution 3 ----

class SerializableMixin:
    def to_dict(self):
        return self.__dict__.copy()

    def to_csv_row(self):
        return ",".join(str(v) for v in self.__dict__.values())

class AuditMixin:
    _audit_log = []

    def record_action(self, action):
        AuditMixin._audit_log.append(f"{type(self).__name__}({getattr(self, 'name', '?')}): {action}")

    @classmethod
    def get_audit_log(cls):
        print("=== Audit Log ===")
        for entry in cls._audit_log:
            print(f"  {entry}")

class ValidateMixin:
    def validate(self):
        for key, val in self.__dict__.items():
            if val is None or val == "":
                raise ValueError(f"Field '{key}' cannot be None or empty")
        return True


class Employee(SerializableMixin, AuditMixin, ValidateMixin):
    def __init__(self, name, role, salary):
        self.name   = name
        self.role   = role
        self.salary = salary

    def promote(self, new_role):
        old_role  = self.role
        self.role = new_role
        self.record_action(f"Promoted from {old_role} to {new_role}")
        print(f"{self.name} promoted to {new_role}")

    def give_raise(self, amount):
        self.salary += amount
        self.record_action(f"Salary raised by ${amount}")
        print(f"{self.name} salary: ${self.salary}")

    def show(self):
        print(f"{self.name} | {self.role} | ${self.salary}")


e1 = Employee("Alice", "Junior Dev", 70000)
e2 = Employee("Bob", "Designer", 65000)

e1.promote("Senior Dev")
e1.give_raise(10000)
e2.give_raise(5000)

AuditMixin.get_audit_log()
print("CSV rows:")
print(e1.to_csv_row())
print(e2.to_csv_row())
"""

"""
# ---- Solution 4 (Answer) ----
# MRO: ['W', 'Y', 'Z', 'X', 'object']
#
# Output:
# W.method
# Y.method
# Z.method
# X.method
#
# Each super() call goes to the NEXT in MRO, not just the direct parent.
# So Y's super() goes to Z, not X. That's why Z.method is also called.
"""
