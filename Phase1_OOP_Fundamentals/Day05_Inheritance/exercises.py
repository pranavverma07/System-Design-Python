"""
Day 5 Exercises: Inheritance
==============================
Use super() in every __init__ of child classes.
Override methods where the child behavior differs from parent.
"""


# =============================================================================
# Exercise 1: Vehicles (Easy)
# =============================================================================
# Create a hierarchy:
#   Vehicle (parent)
#     __init__(self, make, model, year, fuel_type)
#     start(self)    → prints "{make} {model} engine started"
#     stop(self)     → prints "Engine stopped"
#     describe(self) → prints all info
#
#   Car(Vehicle)
#     __init__(self, make, model, year, num_doors)
#     fuel_type is always "Gasoline" for Car
#     honk(self)     → "Beep beep!"
#     describe(self) → calls super() then adds "Doors: X"
#
#   ElectricCar(Car)
#     __init__(self, make, model, year, battery_range_km)
#     fuel_type overridden to "Electric", num_doors=4
#     charge(self)   → "Charging {make} {model}..."
#     describe(self) → calls super() then adds "Battery Range: X km"
#
#   Motorcycle(Vehicle)
#     __init__(self, make, model, year, has_sidecar)
#     fuel_type always "Gasoline"
#     wheelie(self)  → "Doing a wheelie!"
#
# Test all classes.

# --- Your code here ---


# =============================================================================
# Exercise 2: Employee Types (Medium)
# =============================================================================
# Create an HR system:
#   Employee (base)
#     __init__(self, name, id, base_salary)
#     calculate_pay(self)    → returns base_salary
#     describe(self)         → prints name, id, pay
#
#   FullTimeEmployee(Employee)
#     __init__(self, name, id, base_salary, benefits_value)
#     calculate_pay(self)    → base_salary + benefits_value
#     request_leave(self, days) → prints leave request
#
#   PartTimeEmployee(Employee)
#     __init__(self, name, id, hourly_rate, hours_worked)
#     calculate_pay(self)    → hourly_rate * hours_worked
#
#   Contractor(Employee)
#     __init__(self, name, id, daily_rate, days_worked, agency_name)
#     calculate_pay(self)    → daily_rate * days_worked
#     describe(self)         → parent + agency info
#
# Create one of each. Print total payroll (sum of calculate_pay for all).

# --- Your code here ---


# =============================================================================
# Exercise 3: Notification System (Medium)
# =============================================================================
# Design a notification system:
#
#   Notification (base)
#     __init__(self, title, message, recipient)
#     send(self)      → abstract-ish: prints "Sending [type]: {title} to {recipient}"
#     log(self)       → prints "Logged: {title} at [timestamp hint]"
#     preview(self)   → prints notification preview
#
#   EmailNotification(Notification)
#     __init__(self, title, message, recipient, cc=None)
#     send(self)      → override: adds email-specific info (from, cc)
#
#   SMSNotification(Notification)
#     __init__(self, title, message, recipient, phone_number)
#     send(self)      → override: trims message to 160 chars, shows phone
#     is_message_valid(self) → returns True if message <= 160 chars
#
#   PushNotification(Notification)
#     __init__(self, title, message, recipient, device_id)
#     send(self) → override: shows device_id, truncates title to 50 chars
#
# Create and send one of each. Show what each outputs.

# --- Your code here ---


# =============================================================================
# Exercise 4: RPG Class System (Hard)
# =============================================================================
# Build a small RPG character system:
#
#   Character (base)
#     __init__(self, name, level, hp, mp)
#     attack(self, target) → deals base damage (level * 5), prints fight text
#     defend(self)         → reduces incoming damage next hit (set a flag)
#     level_up(self)       → level += 1, hp += 20, mp += 10, prints message
#     show_stats(self)     → prints full stats
#     is_alive(self)       → returns True if hp > 0
#     take_damage(self, dmg) → reduces hp (min 0), checks if dead
#
#   Warrior(Character)
#     __init__(self, name, level)  → hp=100+level*10, mp=30, armor=level*3
#     attack(self, target)         → physical: damage = level*8 - target.armor if exists
#     shield_bash(self, target)    → special skill: stuns target (print stun msg)
#
#   Mage(Character)
#     __init__(self, name, level)  → hp=60+level*5, mp=100+level*15, spell_power=level*10
#     attack(self, target)         → magic: damage = spell_power, costs 10 mp
#     fireball(self, target)       → special: damage = spell_power * 2, costs 30 mp
#                                    if not enough mp: "Not enough mana!"
#
#   Archer(Character)
#     __init__(self, name, level)  → hp=80+level*7, mp=40, arrows=20
#     attack(self, target)         → ranged: damage = level*6, costs 1 arrow
#     multi_shot(self, targets)    → hits all targets, costs 3 arrows each
#
# Simulate a 3-way battle: Warrior vs Mage vs Archer (round-robin attacks).

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

class Vehicle:
    def __init__(self, make, model, year, fuel_type):
        self.make      = make
        self.model     = model
        self.year      = year
        self.fuel_type = fuel_type

    def start(self):
        print(f"{self.make} {self.model} engine started")

    def stop(self):
        print("Engine stopped")

    def describe(self):
        print(f"{self.year} {self.make} {self.model} | Fuel: {self.fuel_type}")


class Car(Vehicle):
    def __init__(self, make, model, year, num_doors):
        super().__init__(make, model, year, "Gasoline")
        self.num_doors = num_doors

    def honk(self):
        print("Beep beep!")

    def describe(self):
        super().describe()
        print(f"  Doors: {self.num_doors}")


class ElectricCar(Car):
    def __init__(self, make, model, year, battery_range_km):
        super().__init__(make, model, year, 4)
        self.fuel_type         = "Electric"
        self.battery_range_km  = battery_range_km

    def charge(self):
        print(f"Charging {self.make} {self.model}...")

    def describe(self):
        super().describe()
        print(f"  Battery Range: {self.battery_range_km} km")


class Motorcycle(Vehicle):
    def __init__(self, make, model, year, has_sidecar):
        super().__init__(make, model, year, "Gasoline")
        self.has_sidecar = has_sidecar

    def wheelie(self):
        print("Doing a wheelie!")


car   = Car("Toyota", "Camry", 2022, 4)
ev    = ElectricCar("Tesla", "Model 3", 2023, 570)
moto  = Motorcycle("Harley-Davidson", "Street 750", 2021, False)

car.describe()
car.honk()
print()
ev.describe()
ev.charge()
print()
moto.describe()
moto.wheelie()
"""

"""
# ---- Solution 2 ----

class Employee:
    def __init__(self, name, emp_id, base_salary):
        self.name        = name
        self.emp_id      = emp_id
        self.base_salary = base_salary

    def calculate_pay(self):
        return self.base_salary

    def describe(self):
        print(f"[{type(self).__name__}] {self.name} (#{self.emp_id}) | Pay: ${self.calculate_pay():,.2f}")


class FullTimeEmployee(Employee):
    def __init__(self, name, emp_id, base_salary, benefits_value):
        super().__init__(name, emp_id, base_salary)
        self.benefits_value = benefits_value

    def calculate_pay(self):
        return self.base_salary + self.benefits_value

    def request_leave(self, days):
        print(f"{self.name} requests {days} days of leave")


class PartTimeEmployee(Employee):
    def __init__(self, name, emp_id, hourly_rate, hours_worked):
        super().__init__(name, emp_id, base_salary=0)
        self.hourly_rate   = hourly_rate
        self.hours_worked  = hours_worked

    def calculate_pay(self):
        return self.hourly_rate * self.hours_worked


class Contractor(Employee):
    def __init__(self, name, emp_id, daily_rate, days_worked, agency_name):
        super().__init__(name, emp_id, base_salary=0)
        self.daily_rate  = daily_rate
        self.days_worked = days_worked
        self.agency_name = agency_name

    def calculate_pay(self):
        return self.daily_rate * self.days_worked

    def describe(self):
        super().describe()
        print(f"  Agency: {self.agency_name}")


employees = [
    FullTimeEmployee("Alice", "E001", 6000, 1200),
    PartTimeEmployee("Bob", "E002", 25, 80),
    Contractor("Charlie", "E003", 500, 15, "TechStaff Inc."),
]

print("=== Payroll Report ===")
total = 0
for emp in employees:
    emp.describe()
    total += emp.calculate_pay()
print(f"Total payroll: ${total:,.2f}")
"""
"""
# ---- Solution 3 (abbreviated) ----

class Notification:
    def __init__(self, title, message, recipient):
        self.title     = title
        self.message   = message
        self.recipient = recipient

    def send(self):
        print(f"Sending [{type(self).__name__}]: '{self.title}' to {self.recipient}")

    def log(self):
        print(f"Logged: '{self.title}'")

    def preview(self):
        print(f"--- Preview ---\\nTo: {self.recipient}\\nTitle: {self.title}\\n{self.message[:80]}")


class EmailNotification(Notification):
    def __init__(self, title, message, recipient, cc=None):
        super().__init__(title, message, recipient)
        self.cc = cc

    def send(self):
        super().send()
        print(f"  From: noreply@system.com  |  CC: {self.cc or 'None'}")


class SMSNotification(Notification):
    def __init__(self, title, message, recipient, phone_number):
        super().__init__(title, message, recipient)
        self.phone_number = phone_number

    def is_message_valid(self):
        return len(self.message) <= 160

    def send(self):
        super().send()
        msg = self.message[:160]
        print(f"  Phone: {self.phone_number} | Chars: {len(msg)}/160")


class PushNotification(Notification):
    def __init__(self, title, message, recipient, device_id):
        super().__init__(title, message, recipient)
        self.device_id = device_id

    def send(self):
        super().send()
        print(f"  Device: {self.device_id} | Title (truncated): {self.title[:50]}")


email = EmailNotification("Welcome!", "Thanks for joining.", "alice@example.com", "admin@example.com")
sms   = SMSNotification("OTP", "Your code is 123456", "+1234567890", "+1234567890")
push  = PushNotification("New Message", "You have a message from Bob", "alice", "DEVICE_XYZ")

for notif in [email, sms, push]:
    notif.send()
    notif.log()
    print()
"""
