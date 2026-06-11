"""
Day 15 Exercises: Behavioral Patterns (Observer, Strategy, Command)
====================================================================
"""

from abc import ABC, abstractmethod


# =============================================================================
# Exercise 1: Event System with Observer (Medium)
# =============================================================================
# Build a simple event system for an e-commerce app:
#
#   EventBus (the Subject)
#     subscribe(event_name, handler) → registers handler for event
#     publish(event_name, **data)    → notifies all handlers for that event
#     unsubscribe(event_name, handler) → removes handler
#
#   OrderService (uses EventBus, publishes events)
#     place_order(order_id, customer, amount) → creates order, publishes "order_placed"
#     ship_order(order_id)                    → publishes "order_shipped"
#     cancel_order(order_id)                  → publishes "order_cancelled"
#
#   Observers (plain functions or classes):
#     email_handler(event, data) → prints "Email: order {id} {event} for {customer}"
#     inventory_handler(event, data) → prints "Inventory: update for order {id}"
#     analytics_handler(event, data) → prints "Analytics: {event} recorded, amount=${amount}"
#
# Subscribe all handlers to "order_placed", only email_handler to "order_shipped".
# Test: place 2 orders, ship 1, cancel 1.

# --- Your code here ---


# =============================================================================
# Exercise 2: Compression Strategy (Medium)
# =============================================================================
# Build a file compression system with different algorithms:
#
#   CompressionStrategy(ABC)
#     compress(self, data: str) -> str
#     decompress(self, data: str) -> str
#     name(self) -> str
#
#   RunLengthEncoding (simple: "aaabbc" → "3a2b1c")
#   ReverseCompression (silly but demonstrates the pattern: reverses the string)
#   UpperCaseCompression (converts to uppercase — simulated "compression")
#
#   FileCompressor
#     __init__(self, strategy: CompressionStrategy)
#     compress_file(self, content) → compresses and prints stats
#     decompress_file(self, compressed) → decompresses and prints stats
#     set_strategy(self, strategy) → swap at runtime
#
# Test with a text string, compress with all strategies, decompress each.
# Verify decompress(compress(text)) == text for each strategy.

# --- Your code here ---


# =============================================================================
# Exercise 3: Smart Home Command with Undo (Medium)
# =============================================================================
# Model a smart home remote control:
#
#   Command(ABC): execute(), undo()
#
#   Devices:
#     Light(name, brightness=0):
#       turn_on(self), turn_off(self), set_brightness(level)
#     Thermostat(temp=20):
#       set_temp(self, temp), get_temp(self)
#     TV(channel=1, volume=10):
#       turn_on(self), turn_off(self), set_channel(ch), set_volume(v)
#
#   Commands:
#     LightOnCommand(light)          → execute: on; undo: off
#     LightOffCommand(light)         → execute: off; undo: on
#     SetBrightnessCommand(light, level) → execute: set; undo: restore old level
#     ThermostatCommand(thermostat, temp) → execute: set; undo: restore old temp
#     TVChannelCommand(tv, channel)  → execute: set channel; undo: restore
#
#   Remote(has a command history):
#     press(command)  → executes and records
#     undo()          → undoes last command
#     undo_all()      → undoes ALL commands in reverse
#
# Scenario: Turn on lights, set brightness 80, set thermostat to 22, watch channel 5.
# Then: undo last 2 commands. Then undo_all.
# Print device state after each operation.

# --- Your code here ---


# =============================================================================
# Exercise 4: Full System: Task Scheduler (Hard)
# =============================================================================
# Combine Strategy + Command + Observer:
#
#   Task (the command)
#     __init__(self, name, action_fn, priority=1)
#     execute(self) → runs action_fn, notifies observers (SUCCESS/FAILURE)
#     __repr__(self) → "Task(name, priority=N)"
#
#   SchedulingStrategy(ABC)
#     schedule(self, tasks: list) → returns ordered list of tasks
#
#   FIFOStrategy → first in, first out (original order)
#   PriorityStrategy → sort by priority descending
#   RoundRobinStrategy → alternates between high/low priority
#
#   TaskScheduler (the main class)
#     __init__(self, strategy)
#     add_task(self, task)
#     set_strategy(self, strategy) → swap at runtime
#     subscribe(self, observer_fn) → observer for task events
#     run_all(self) → runs all tasks in strategy order, notifies observers
#
# Test: Add 5 tasks (different priorities), run with each strategy.
# Add a logging observer that prints each task's result.

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

class EventBus:
    def __init__(self):
        self._handlers = {}

    def subscribe(self, event, handler):
        self._handlers.setdefault(event, []).append(handler)

    def unsubscribe(self, event, handler):
        if event in self._handlers:
            self._handlers[event].remove(handler)

    def publish(self, event, **data):
        for handler in self._handlers.get(event, []):
            handler(event, data)


class OrderService:
    def __init__(self, bus: EventBus):
        self._bus    = bus
        self._orders = {}

    def place_order(self, order_id, customer, amount):
        self._orders[order_id] = {"customer": customer, "amount": amount, "status": "placed"}
        self._bus.publish("order_placed", id=order_id, customer=customer, amount=amount)

    def ship_order(self, order_id):
        if order_id in self._orders:
            self._orders[order_id]["status"] = "shipped"
            self._bus.publish("order_shipped", id=order_id,
                              customer=self._orders[order_id]["customer"])

    def cancel_order(self, order_id):
        if order_id in self._orders:
            self._orders[order_id]["status"] = "cancelled"
            self._bus.publish("order_cancelled", id=order_id,
                              customer=self._orders[order_id]["customer"])


def email_handler(event, data):
    print(f"Email: order {data.get('id')} {event.replace('_', ' ')} for {data.get('customer')}")

def inventory_handler(event, data):
    print(f"Inventory: update for order {data.get('id')}")

def analytics_handler(event, data):
    amount = data.get('amount', 0)
    print(f"Analytics: {event} recorded, amount=${amount:.2f}")


bus = EventBus()
bus.subscribe("order_placed", email_handler)
bus.subscribe("order_placed", inventory_handler)
bus.subscribe("order_placed", analytics_handler)
bus.subscribe("order_shipped", email_handler)

service = OrderService(bus)
service.place_order("ORD001", "Alice", 299.99)
service.place_order("ORD002", "Bob", 149.50)
service.ship_order("ORD001")
service.cancel_order("ORD002")
"""

"""
# ---- Solution 2 ----

class CompressionStrategy(ABC):
    @abstractmethod
    def compress(self, data): pass
    @abstractmethod
    def decompress(self, data): pass
    def name(self): return type(self).__name__

class RunLengthEncoding(CompressionStrategy):
    def compress(self, data):
        result, i = [], 0
        while i < len(data):
            count, char = 1, data[i]
            while i + count < len(data) and data[i + count] == char:
                count += 1
            result.append(f"{count}{char}")
            i += count
        return "".join(result)

    def decompress(self, data):
        result, i = [], 0
        while i < len(data):
            count = ""
            while i < len(data) and data[i].isdigit():
                count += data[i]; i += 1
            if i < len(data):
                result.append(data[i] * int(count))
                i += 1
        return "".join(result)

class ReverseCompression(CompressionStrategy):
    def compress(self, data): return data[::-1]
    def decompress(self, data): return data[::-1]

class UpperCaseCompression(CompressionStrategy):
    def compress(self, data): return data.upper()
    def decompress(self, data): return data.lower()


class FileCompressor:
    def __init__(self, strategy):
        self._strategy = strategy

    def set_strategy(self, strategy):
        self._strategy = strategy

    def compress_file(self, content):
        compressed = self._strategy.compress(content)
        ratio = len(compressed) / len(content) if content else 1
        print(f"[{self._strategy.name()}] {len(content)} → {len(compressed)} chars (ratio: {ratio:.2f})")
        return compressed

    def decompress_file(self, compressed):
        return self._strategy.decompress(compressed)


text = "aaabbbccddddeeee hello world"
compressor = FileCompressor(RunLengthEncoding())

for strategy in [RunLengthEncoding(), ReverseCompression(), UpperCaseCompression()]:
    compressor.set_strategy(strategy)
    compressed = compressor.compress_file(text)
    recovered  = compressor.decompress_file(compressed)
    print(f"  Roundtrip OK: {recovered == text}")
"""
