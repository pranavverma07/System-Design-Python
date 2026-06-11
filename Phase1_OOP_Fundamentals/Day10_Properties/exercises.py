"""
Day 10 Exercises: Properties, Getters & Setters
=================================================
Use @property for all controlled access.
No get_x() / set_x() methods — that's the old way.
"""


# =============================================================================
# Exercise 1: Person with Validated Age (Easy)
# =============================================================================
# Create a `Person` class:
#   __init__(self, name, age, email)
#
#   Properties:
#     name  → getter returns name
#           → setter: strip whitespace, raise ValueError if empty
#     age   → getter returns age
#           → setter: must be 0–150
#     email → getter returns email
#           → setter: must contain "@" and ".", store in lowercase
#
#   Computed properties (read-only):
#     is_adult     → True if age >= 18
#     age_category → "child" (<13), "teenager" (13-17), "adult" (18-64), "senior" (65+)
#
#   __repr__(self) → "Person(Alice, 25, alice@email.com)"
#
# Test: valid creation, then test each invalid case.

# --- Your code here ---


# =============================================================================
# Exercise 2: Product with Price Management (Medium)
# =============================================================================
# Create a `Product` class:
#   __init__(self, name, price, stock)
#
#   Properties:
#     name  → getter; setter: non-empty string
#     price → getter; setter: must be >= 0; auto-round to 2 decimal places
#     stock → getter; setter: must be >= 0 (integer)
#
#   Computed properties (read-only):
#     is_available       → True if stock > 0
#     discounted_price   → price * (1 - discount_rate) where discount_rate is
#                          a class variable starting at 0
#     price_with_tax     → price * 1.18 (18% GST)
#
#   Class property:
#     discount_rate → class variable, setter validates 0.0–0.5
#
#   Methods:
#     sell(qty)    → reduces stock, raises ValueError if not enough stock
#     restock(qty) → increases stock
#
#   __str__(self) → "ProductName | $price (${discounted_price} after discount) | Stock: X"

# --- Your code here ---


# =============================================================================
# Exercise 3: Smart Thermostat (Medium)
# =============================================================================
# Revisit the thermostat from Day 4, now using properties:
#
#   __init__(self, room_name, current_temp=20.0)
#
#   Properties:
#     room_name    → read-only
#     temperature  → getter returns current temp in Celsius
#                  → setter: validates MIN_TEMP (10) to MAX_TEMP (35)
#                             auto-rounds to 1 decimal place
#     target_temp  → read-only (can only be set via set_target())
#     is_heating   → True if current_temp < target_temp
#     is_cooling   → True if current_temp > target_temp
#     status_text  → "Heating", "Cooling", or "Stable"
#
#   Methods:
#     set_target(self, temp)   → validates range, sets __target_temp
#     simulate_step(self)      → moves temperature 0.5° toward target (for simulation)
#     display(self)            → prints full status

# --- Your code here ---


# =============================================================================
# Exercise 4: Full Stack: User Account System (Hard)
# =============================================================================
# Build a complete `UserAccount` class using everything from Phase 1:
#   - Encapsulation (private attributes)
#   - Properties (validated getters/setters)
#   - Class variables (user count)
#   - Magic methods (__str__, __repr__, __eq__)
#   - Static methods (validation helpers)
#
#   __init__(self, username, email, password)
#       → auto-assigns user_id (class counter)
#       → stores password as "hashed" (append "_hashed" to simulate)
#
#   Properties:
#     username → read-only after creation
#     email    → getter/setter with validation
#     user_id  → read-only
#     is_active → read/write bool
#     role     → one of "user", "admin", "moderator"; default "user"
#
#   Computed properties:
#     display_name → "@username"
#     profile_url  → "https://app.com/users/{user_id}"
#
#   Methods:
#     change_password(old_pw, new_pw)  → validates old, sets new hashed
#     check_password(pw)               → returns True if matches
#     promote(new_role)                → changes role if valid
#     deactivate()                     → sets is_active = False
#     to_dict()                        → returns public profile as dict
#
#   Static:
#     is_valid_username(u)  → alphanumeric + underscore, 3-20 chars
#     is_valid_email(e)     → contains "@" and "."
#     is_strong_password(p) → 8+ chars, has digit, has uppercase
#
#   Class:
#     total_users()         → returns count
#
#   __str__  → "@username (email) — role"
#   __repr__ → "UserAccount(id=X, username='...')"
#   __eq__   → same user_id

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

class Person:
    def __init__(self, name, age, email):
        self.name  = name
        self.age   = age
        self.email = email

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be empty")
        self._name = value

    @property
    def age(self):
        return self._age

    @age.setter
    def age(self, value):
        if not (0 <= value <= 150):
            raise ValueError(f"Age must be 0–150, got {value}")
        self._age = value

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        value = value.lower().strip()
        if "@" not in value or "." not in value:
            raise ValueError("Invalid email")
        self._email = value

    @property
    def is_adult(self):
        return self._age >= 18

    @property
    def age_category(self):
        if self._age < 13:   return "child"
        if self._age < 18:   return "teenager"
        if self._age < 65:   return "adult"
        return "senior"

    def __repr__(self):
        return f"Person({self._name}, {self._age}, {self._email})"


p = Person("  Alice  ", 25, "ALICE@EMAIL.COM")
print(p)
print(p.is_adult, p.age_category)

try: Person("", 25, "x@x.com")
except ValueError as e: print(e)

try: Person("Bob", 200, "b@b.com")
except ValueError as e: print(e)

try: Person("Bob", 25, "notanemail")
except ValueError as e: print(e)
"""

"""
# ---- Solution 2 ----

class Product:
    _discount_rate = 0.0

    @classmethod
    def get_discount_rate(cls):
        return cls._discount_rate

    @classmethod
    def set_discount_rate(cls, rate):
        if not (0.0 <= rate <= 0.5):
            raise ValueError("Discount rate must be 0.0–0.5")
        cls._discount_rate = rate

    def __init__(self, name, price, stock):
        self.name  = name
        self.price = price
        self.stock = stock

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Name must be non-empty string")
        self._name = value.strip()

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        if value < 0:
            raise ValueError("Price cannot be negative")
        self._price = round(value, 2)

    @property
    def stock(self):
        return self._stock

    @stock.setter
    def stock(self, value):
        if not isinstance(value, int) or value < 0:
            raise ValueError("Stock must be non-negative integer")
        self._stock = value

    @property
    def is_available(self):
        return self._stock > 0

    @property
    def discounted_price(self):
        return round(self._price * (1 - Product._discount_rate), 2)

    @property
    def price_with_tax(self):
        return round(self._price * 1.18, 2)

    def sell(self, qty):
        if qty > self._stock:
            raise ValueError(f"Only {self._stock} in stock")
        self._stock -= qty

    def restock(self, qty):
        self._stock += qty

    def __str__(self):
        return (f"{self._name} | ${self._price:.2f} "
                f"(${self.discounted_price:.2f} after discount) | Stock: {self._stock}")


p = Product("Laptop", 999.99, 50)
print(p)
Product.set_discount_rate(0.1)  # 10% off
print(p)
p.sell(10)
print(f"After selling 10: Stock={p.stock}")
print(f"Available: {p.is_available}")
"""
