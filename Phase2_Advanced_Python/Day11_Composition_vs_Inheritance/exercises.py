"""
Day 11 Exercises: Composition vs Inheritance
=============================================
For each exercise, think before coding: "Is this is-a or has-a?"
Refactor exercises will give you an inheritance design to improve.
"""


# =============================================================================
# Exercise 1: Computer Build System (Easy)
# =============================================================================
# Design a computer using COMPOSITION.
# Components (each is a separate class):
#   CPU(brand, cores, ghz)         → describe() → "Intel i9 (8 cores @ 3.5GHz)"
#   RAM(size_gb, type)             → describe() → "16GB DDR4"
#   Storage(size_gb, storage_type) → describe() → "512GB SSD"
#   GPU(brand, vram_gb)            → describe() → "NVIDIA RTX 4090 (24GB VRAM)"
#
# Computer(name, cpu, ram, storage, gpu=None):
#   boot(self)    → prints startup sequence using each component
#   specs(self)   → prints all component descriptions
#   benchmark(self) → returns "score" = cpu.cores * cpu.ghz * ram.size_gb
#
# Create 3 different computers with different component combinations.
# Print specs and benchmark for each.

# --- Your code here ---


# =============================================================================
# Exercise 2: Refactor from Inheritance to Composition (Medium)
# =============================================================================
# This inheritance design has problems. Refactor it to use composition.

class BasicReport:
    def generate(self, data):
        return f"Report: {data}"

class PDFBasicReport(BasicReport):
    def generate(self, data):
        return f"PDF Report: {data}"

class ExcelBasicReport(BasicReport):
    def generate(self, data):
        return f"Excel Report: {data}"

class SortedPDFBasicReport(PDFBasicReport):
    def generate(self, data):
        sorted_data = sorted(data) if isinstance(data, list) else data
        return f"PDF Sorted Report: {sorted_data}"

class SortedExcelBasicReport(ExcelBasicReport):
    def generate(self, data):
        sorted_data = sorted(data) if isinstance(data, list) else data
        return f"Excel Sorted Report: {sorted_data}"

# Problem: every new format × every new processing option = N×M subclasses!
# Refactor using composition:
#   - Separate "Format" classes: PDFFormat, ExcelFormat, HTMLFormat
#   - Separate "Processor" classes: NoProcessor, SortProcessor, FilterProcessor
#   - Report(formatter, processor) that combines them

# --- Your refactored code here ---


# =============================================================================
# Exercise 3: Game Character with Abilities (Medium)
# =============================================================================
# Design a game character system using composition for abilities.
#
# Ability classes (each independent):
#   FireAttack     → use_ability(target) → "Shoots fireball at {target} for 40 dmg"
#   IceAttack      → use_ability(target) → "Freezes {target} for 30 dmg"
#   HealingSpell   → use_ability(target) → "Heals {target} for 50 HP"
#   ShieldSpell    → use_ability(target) → "Shields {target}: +20 defense"
#   LightningBolt  → use_ability(target) → "Strikes {target} with lightning: 60 dmg"
#
# Character(name, health, abilities: list)
#   use_ability(self, ability_index, target)
#   list_abilities(self)  → prints all ability names
#   add_ability(self, ability)
#   remove_ability(self, index)
#   show_stats(self)
#
# Create:
#   Mage with: FireAttack, IceAttack, LightningBolt
#   Priest with: HealingSpell, ShieldSpell
#   Paladin with: ShieldSpell, HealingSpell, LightningBolt (mix!)
#
# Show that adding a new ability class doesn't require changing Character.

# --- Your code here ---


# =============================================================================
# Exercise 4: Order Processing Pipeline (Hard)
# =============================================================================
# Build an order processing system using composition for each step.
#
# Validator classes:
#   StockValidator   → validate(order) → True if all items in stock
#   AddressValidator → validate(order) → True if address has street, city, zip
#   PaymentValidator → validate(order) → True if amount > 0
#
# Calculator classes:
#   FlatRateShipping   → calculate_shipping(order) → returns $5.99
#   WeightBasedShipping → calculate_shipping(order) → returns order['weight'] * 2.5
#   FreeShipping        → calculate_shipping(order) → returns 0.0
#
# Notifier classes:
#   EmailNotifier    → notify(order) → "Email sent to {customer} about order {id}"
#   SMSNotifier      → notify(order) → "SMS sent to {phone}"
#   NoNotification   → notify(order) → does nothing
#
# OrderProcessor(validators, shipping_calculator, notifier)
#   process(order)  → runs all validators → calculates shipping → notifies
#                     order is a dict with keys: id, customer, items, amount, etc.
#
# Create 3 different processor configurations and process 2 orders each.

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

class CPU:
    def __init__(self, brand, cores, ghz):
        self.brand, self.cores, self.ghz = brand, cores, ghz
    def describe(self):
        return f"{self.brand} ({self.cores} cores @ {self.ghz}GHz)"

class RAM:
    def __init__(self, size_gb, ram_type):
        self.size_gb, self.ram_type = size_gb, ram_type
    def describe(self):
        return f"{self.size_gb}GB {self.ram_type}"

class Storage:
    def __init__(self, size_gb, storage_type):
        self.size_gb, self.storage_type = size_gb, storage_type
    def describe(self):
        return f"{self.size_gb}GB {self.storage_type}"

class GPU:
    def __init__(self, brand, vram_gb):
        self.brand, self.vram_gb = brand, vram_gb
    def describe(self):
        return f"{self.brand} ({self.vram_gb}GB VRAM)"

class Computer:
    def __init__(self, name, cpu, ram, storage, gpu=None):
        self.name    = name
        self._cpu    = cpu
        self._ram    = ram
        self._storage = storage
        self._gpu    = gpu

    def boot(self):
        print(f"Starting {self.name}...")
        print(f"  CPU: {self._cpu.describe()}")
        print(f"  RAM: {self._ram.describe()}")
        if self._gpu:
            print(f"  GPU: {self._gpu.describe()}")
        print(f"  Storage: {self._storage.describe()}")
        print("  Boot complete.")

    def specs(self):
        print(f"=== {self.name} Specs ===")
        print(f"  CPU:     {self._cpu.describe()}")
        print(f"  RAM:     {self._ram.describe()}")
        print(f"  Storage: {self._storage.describe()}")
        if self._gpu:
            print(f"  GPU:     {self._gpu.describe()}")

    def benchmark(self):
        return self._cpu.cores * self._cpu.ghz * self._ram.size_gb


gaming = Computer("Gaming Rig",
    CPU("Intel i9", 8, 3.5), RAM(32, "DDR5"), Storage(2000, "NVMe SSD"),
    GPU("NVIDIA RTX 4090", 24))

office = Computer("Office PC",
    CPU("Intel i5", 4, 2.8), RAM(16, "DDR4"), Storage(512, "SSD"))

laptop = Computer("MacBook",
    CPU("Apple M2", 8, 3.2), RAM(16, "LPDDR5"), Storage(512, "SSD"),
    GPU("Apple M2 GPU", 10))

for pc in [gaming, office, laptop]:
    pc.specs()
    print(f"  Benchmark: {pc.benchmark():.0f}")
    print()
"""

"""
# ---- Solution 2 (Refactored) ----

class PDFFormat:
    def format(self, data): return f"PDF Report: {data}"

class ExcelFormat:
    def format(self, data): return f"Excel Report: {data}"

class HTMLFormat:
    def format(self, data): return f"HTML Report: {data}"

class NoProcessor:
    def process(self, data): return data

class SortProcessor:
    def process(self, data):
        return sorted(data) if isinstance(data, list) else data

class FilterProcessor:
    def __init__(self, predicate):
        self.predicate = predicate
    def process(self, data):
        return [x for x in data if self.predicate(x)] if isinstance(data, list) else data

class Report:
    def __init__(self, formatter, processor=None):
        self._formatter  = formatter
        self._processor  = processor or NoProcessor()

    def generate(self, data):
        processed = self._processor.process(data)
        return self._formatter.format(processed)


data = [5, 1, 3, 2, 4]

r1 = Report(PDFFormat(), SortProcessor())
r2 = Report(ExcelFormat(), FilterProcessor(lambda x: x > 2))
r3 = Report(HTMLFormat())

print(r1.generate(data))
print(r2.generate(data))
print(r3.generate(data))
"""

"""
# ---- Solution 3 ----

class FireAttack:
    def use_ability(self, target): print(f"Shoots fireball at {target} for 40 dmg")

class IceAttack:
    def use_ability(self, target): print(f"Freezes {target} for 30 dmg")

class HealingSpell:
    def use_ability(self, target): print(f"Heals {target} for 50 HP")

class ShieldSpell:
    def use_ability(self, target): print(f"Shields {target}: +20 defense")

class LightningBolt:
    def use_ability(self, target): print(f"Strikes {target} with lightning: 60 dmg")

class Character:
    def __init__(self, name, health, abilities):
        self.name       = name
        self.health     = health
        self._abilities = list(abilities)

    def use_ability(self, index, target):
        if 0 <= index < len(self._abilities):
            self._abilities[index].use_ability(target)
        else:
            print("Invalid ability index")

    def list_abilities(self):
        print(f"{self.name}'s abilities:")
        for i, ability in enumerate(self._abilities):
            print(f"  [{i}] {type(ability).__name__}")

    def add_ability(self, ability):
        self._abilities.append(ability)

    def show_stats(self):
        print(f"{self.name} | HP: {self.health} | Abilities: {len(self._abilities)}")


mage   = Character("Merlin", 70, [FireAttack(), IceAttack(), LightningBolt()])
priest = Character("Arthas", 90, [HealingSpell(), ShieldSpell()])

mage.list_abilities()
mage.use_ability(0, "Dragon")
mage.use_ability(2, "Skeleton")

priest.list_abilities()
priest.use_ability(0, "Warrior")
"""
