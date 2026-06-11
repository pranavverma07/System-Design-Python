"""
Day 4 Exercises: Encapsulation
================================
Use private (__) and protected (_) naming appropriately.
Every class should have a controlled public interface.
"""


# =============================================================================
# Exercise 1: Password Manager (Easy)
# =============================================================================
# Create a `PasswordManager` class that stores a password securely:
#   __init__(self, username, password)
#       → stores username as public, password as PRIVATE
#       → password must be at least 8 characters long
#
#   change_password(self, old_password, new_password)
#       → only changes if old_password matches, new one is valid
#   check_password(self, password)  → returns True if correct
#   get_username(self)              → returns username
#   show_info(self)                 → prints username and "Password: ****"
#
# Test: valid creation, wrong old password change, valid change, check_password.

# --- Your code here ---


# =============================================================================
# Exercise 2: Inventory Item (Medium)
# =============================================================================
# Create an `InventoryItem` class for a store:
#   Private: __name, __price, __quantity, __reorder_level
#   Class var: total_items = 0 (count of all items in system)
#
#   __init__(self, name, price, quantity, reorder_level=10)
#   sell(self, qty)            → reduces quantity, prints sale info,
#                                if below reorder_level: print reorder warning
#   restock(self, qty)         → adds to quantity
#   apply_discount(self, pct)  → reduces price by pct %
#   needs_reorder(self)        → returns True if quantity < reorder_level
#   show(self)                 → prints all info
#
#   get_total_value(self)      → returns price * quantity
#
# Create 3 items. Sell until reorder warning triggers. Show total inventory value.

# --- Your code here ---


# =============================================================================
# Exercise 3: Secure Bank Account (Medium)
# =============================================================================
# Build a fully encapsulated `SecureBankAccount`:
#   Private: __owner, __balance, __pin, __transaction_history, __is_locked
#
#   __init__(self, owner, initial_balance, pin)
#
#   unlock(self, pin)                 → checks pin, sets __is_locked = False
#   lock(self)                        → locks the account
#   deposit(self, amount, pin)        → must unlock first (verify pin inline)
#   withdraw(self, amount, pin)       → validates pin, checks balance
#   get_balance(self, pin)            → returns balance if pin correct
#   get_history(self, pin)            → returns transaction history if pin correct
#   show_summary(self)                → shows owner name and masked balance "****"
#
#   Private helper: __verify_pin(pin) → returns True/False
#   Private helper: __record(event)   → appends to history
#
# Test all operations including wrong PIN attempts.

# --- Your code here ---


# =============================================================================
# Exercise 4: Game Character (Hard)
# =============================================================================
# Design a `GameCharacter` class with full encapsulation:
#
#   Private: __name, __health, __max_health, __level, __experience, __is_alive
#   Protected: _attack_power, _defense  (subclasses will override these)
#
#   __init__(self, name, max_health, attack_power, defense)
#
#   take_damage(self, amount)     → reduces health (minimum 0), updates __is_alive
#   heal(self, amount)            → increases health (max: __max_health)
#   attack(self, other_character) → deals damage based on _attack_power vs target's defense
#                                    damage = max(1, attacker.attack - defender.defense)
#   gain_experience(self, xp)     → adds xp; every 100 xp = level up
#   level_up(self)                → private: increases level, boosts stats, prints message
#
#   is_alive(self)     → returns __is_alive
#   show_stats(self)   → prints health bar and all stats
#
# Private: __calculate_damage(other) → returns damage value
# Static:  health_bar(current, max, width=20) → returns visual bar like "[████░░░░] 60%"
#
# Create two characters and simulate a battle.

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

class PasswordManager:

    def __init__(self, username, password):
        if len(password) < 8:
            raise ValueError("Password must be at least 8 characters")
        self.username  = username
        self.__password = password

    def check_password(self, password):
        return self.__password == password

    def change_password(self, old_password, new_password):
        if not self.check_password(old_password):
            print("Incorrect old password")
            return
        if len(new_password) < 8:
            print("New password must be at least 8 characters")
            return
        self.__password = new_password
        print("Password changed successfully")

    def get_username(self):
        return self.username

    def show_info(self):
        print(f"Username: {self.username} | Password: {'*' * len(self.__password)}")


pm = PasswordManager("alice", "securepass")
pm.show_info()
print(pm.check_password("wrong"))        # False
pm.change_password("wrong", "newpass8") # Incorrect old password
pm.change_password("securepass", "new") # Too short
pm.change_password("securepass", "newpassword123")
print(pm.check_password("newpassword123"))  # True
pm.show_info()
"""

"""
# ---- Solution 2 ----

class InventoryItem:

    total_items = 0

    def __init__(self, name, price, quantity, reorder_level=10):
        self.__name          = name
        self.__price         = price
        self.__quantity      = quantity
        self.__reorder_level = reorder_level
        InventoryItem.total_items += 1

    def sell(self, qty):
        if qty > self.__quantity:
            print(f"Cannot sell {qty} units of '{self.__name}'. Only {self.__quantity} available.")
            return
        self.__quantity -= qty
        print(f"Sold {qty} x '{self.__name}'. Remaining: {self.__quantity}")
        if self.needs_reorder():
            print(f"  ⚠ REORDER ALERT: '{self.__name}' is below reorder level ({self.__reorder_level})")

    def restock(self, qty):
        self.__quantity += qty
        print(f"Restocked '{self.__name}' by {qty}. Total: {self.__quantity}")

    def apply_discount(self, pct):
        self.__price *= (1 - pct / 100)
        print(f"'{self.__name}' new price after {pct}% discount: ${self.__price:.2f}")

    def needs_reorder(self):
        return self.__quantity < self.__reorder_level

    def get_total_value(self):
        return self.__price * self.__quantity

    def show(self):
        print(f"Item: {self.__name} | Price: ${self.__price:.2f} | "
              f"Qty: {self.__quantity} | Value: ${self.get_total_value():.2f}")


laptop  = InventoryItem("Laptop", 999.99, 50, reorder_level=5)
mouse   = InventoryItem("Mouse", 29.99, 8, reorder_level=5)
monitor = InventoryItem("Monitor", 349.99, 20)

mouse.sell(5)   # triggers reorder warning
laptop.apply_discount(10)

total = sum([laptop.get_total_value(), mouse.get_total_value(), monitor.get_total_value()])
print(f"Total inventory value: ${total:.2f}")
"""

"""
# ---- Solution 3 ----

class SecureBankAccount:

    def __init__(self, owner, initial_balance, pin):
        self.__owner               = owner
        self.__balance             = initial_balance
        self.__pin                 = pin
        self.__transaction_history = []
        self.__is_locked           = True

    def __verify_pin(self, pin):
        return self.__pin == pin

    def __record(self, event):
        self.__transaction_history.append(event)

    def unlock(self, pin):
        if self.__verify_pin(pin):
            self.__is_locked = False
            print("Account unlocked")
        else:
            print("Wrong PIN")

    def lock(self):
        self.__is_locked = True
        print("Account locked")

    def deposit(self, amount, pin):
        if not self.__verify_pin(pin):
            print("Wrong PIN")
            return
        if amount <= 0:
            print("Invalid deposit amount")
            return
        self.__balance += amount
        self.__record(f"Deposit: +${amount}")
        print(f"Deposited ${amount}. Balance: ${self.__balance}")

    def withdraw(self, amount, pin):
        if not self.__verify_pin(pin):
            print("Wrong PIN")
            return
        if amount > self.__balance:
            print("Insufficient funds")
            return
        self.__balance -= amount
        self.__record(f"Withdrawal: -${amount}")
        print(f"Withdrew ${amount}. Balance: ${self.__balance}")

    def get_balance(self, pin):
        if not self.__verify_pin(pin):
            print("Wrong PIN")
            return None
        return self.__balance

    def get_history(self, pin):
        if not self.__verify_pin(pin):
            print("Wrong PIN")
            return []
        return self.__transaction_history

    def show_summary(self):
        print(f"Account holder: {self.__owner} | Balance: ****")


acc = SecureBankAccount("Alice", 1000, "1234")
acc.show_summary()
acc.deposit(500, "0000")    # Wrong PIN
acc.deposit(500, "1234")    # OK
acc.withdraw(200, "1234")   # OK
print(acc.get_balance("1234"))
print(acc.get_history("1234"))
"""

"""
# ---- Solution 4 ----

class GameCharacter:

    def __init__(self, name, max_health, attack_power, defense):
        self.__name        = name
        self.__max_health  = max_health
        self.__health      = max_health
        self.__level       = 1
        self.__experience  = 0
        self.__is_alive    = True
        self._attack_power = attack_power
        self._defense      = defense

    def take_damage(self, amount):
        self.__health = max(0, self.__health - amount)
        if self.__health == 0:
            self.__is_alive = False
            print(f"{self.__name} has been defeated!")
        else:
            print(f"{self.__name} takes {amount} damage. Health: {self.__health}/{self.__max_health}")

    def heal(self, amount):
        if not self.__is_alive:
            print(f"{self.__name} is defeated and cannot heal")
            return
        self.__health = min(self.__max_health, self.__health + amount)
        print(f"{self.__name} heals {amount}. Health: {self.__health}/{self.__max_health}")

    def attack(self, other):
        if not self.__is_alive:
            print(f"{self.__name} cannot attack — defeated")
            return
        damage = self.__calculate_damage(other)
        print(f"{self.__name} attacks {other.__name} for {damage} damage!")
        other.take_damage(damage)
        self.gain_experience(10)

    def __calculate_damage(self, other):
        return max(1, self._attack_power - other._defense)

    def gain_experience(self, xp):
        self.__experience += xp
        if self.__experience >= 100:
            self.__experience -= 100
            self.__level_up()

    def __level_up(self):
        self.__level       += 1
        self.__max_health  += 20
        self.__health      += 20
        self._attack_power += 5
        self._defense      += 2
        print(f"*** {self.__name} leveled up to Level {self.__level}! ***")

    def is_alive(self):
        return self.__is_alive

    def show_stats(self):
        bar = GameCharacter.health_bar(self.__health, self.__max_health)
        print(f"=== {self.__name} (Lv.{self.__level}) ===")
        print(f"  HP: {bar} {self.__health}/{self.__max_health}")
        print(f"  ATK: {self._attack_power} | DEF: {self._defense} | XP: {self.__experience}")

    @staticmethod
    def health_bar(current, max_val, width=20):
        filled = int(width * current / max_val)
        bar = "#" * filled + "." * (width - filled)
        return f"[{bar}]"


warrior = GameCharacter("Warrior", 100, 25, 10)
mage    = GameCharacter("Mage", 70, 40, 5)

warrior.show_stats()
mage.show_stats()

print("\\n--- Battle! ---")
while warrior.is_alive() and mage.is_alive():
    warrior.attack(mage)
    if mage.is_alive():
        mage.attack(warrior)

print("\\n--- Final Stats ---")
warrior.show_stats()
mage.show_stats()
"""
