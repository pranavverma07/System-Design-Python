"""
Day 8 Exercises: Abstract Classes & Interfaces
================================================
Every abstract class must use ABC + @abstractmethod.
Verify that you CANNOT instantiate your abstract classes directly.
"""

from abc import ABC, abstractmethod


# =============================================================================
# Exercise 1: Animal Sound System (Easy)
# =============================================================================
# Create an abstract `Animal` class with:
#   Abstract: speak(self)  → returns a string sound
#   Abstract: move(self)   → returns description of how it moves
#   Concrete: describe(self) → prints name, sound, movement
#
# Implement: Dog, Cat, Bird, Fish
#   Each has __init__(self, name)
#   Each implements speak() and move() uniquely
#
# Verify: Animal() raises TypeError
# Create one of each and call describe() on all.

# --- Your code here ---


# =============================================================================
# Exercise 2: Storage Backend (Medium)
# =============================================================================
# Design an abstract `StorageBackend`:
#   Abstract: save(self, key, value)   → saves data
#   Abstract: load(self, key)          → returns data or None
#   Abstract: delete(self, key)        → removes data
#   Abstract: exists(self, key)        → returns bool
#   Concrete: save_many(self, data_dict) → calls save() for each key-value pair
#   Concrete: load_many(self, keys)      → returns {key: load(key)} for all keys
#
# Implement:
#   InMemoryStorage  → uses a dict internally
#   FileStorage      → simulate with a dict (pretend it's files)
#                      print "Writing to disk: {key}" on save, "Reading: {key}" on load
#
# Test both implementations with the same operations.
# The concrete save_many and load_many should work identically for both.

# --- Your code here ---


# =============================================================================
# Exercise 3: Notification Service (Medium)
# =============================================================================
# Create abstract `NotificationService`:
#   Abstract: send(self, recipient, subject, body) → returns bool (success/fail)
#   Abstract: validate_recipient(self, recipient)  → returns bool
#   Abstract: get_channel_name(self)               → returns string name
#   Concrete: broadcast(self, recipients, subject, body)
#             → sends to all valid recipients, returns count of successful sends
#             → skip invalid recipients and print warning
#
# Implement:
#   EmailService(NotificationService)
#     validate_recipient → must contain "@" and "."
#     send → prints email send details
#
#   SMSService(NotificationService)
#     validate_recipient → must be 10 digits
#     send → prints SMS send details, fails (returns False) if body > 160 chars
#
#   SlackService(NotificationService)
#     __init__(self, workspace)
#     validate_recipient → must start with "#" (channel) or "@" (user)
#     send → prints Slack message details
#
# Test broadcast with a list that has some invalid recipients mixed in.

# --- Your code here ---


# =============================================================================
# Exercise 4: Data Pipeline (Hard)
# =============================================================================
# Build an abstract data processing pipeline:
#
#   DataSource(ABC)
#     Abstract: read(self)    → returns list of records
#     Abstract: get_name(self) → returns source name
#     Concrete: read_filtered(self, predicate) → reads then filters
#
#   DataProcessor(ABC)
#     Abstract: process(self, records) → transforms list of records, returns new list
#     Abstract: get_description(self)  → returns what this processor does
#
#   DataSink(ABC)
#     Abstract: write(self, records)   → writes/stores records
#     Abstract: get_destination(self)  → returns destination description
#
#   Pipeline (concrete — not abstract)
#     __init__(self, source, processors, sink)
#     run(self)  → reads from source, applies all processors in order, writes to sink
#                  prints stats: records read, processed, written
#
# Implement:
#   CSVSource(DataSource)      → simulates reading CSV (return hardcoded dicts)
#   JSONSource(DataSource)     → simulates reading JSON
#   FilterProcessor(DataProcessor) → filters records by a key-value condition
#   TransformProcessor(DataProcessor) → applies a function to each record
#   ConsoleSink(DataSink)      → prints records
#   ListSink(DataSink)         → stores records in a list
#
# Build and run a pipeline: CSVSource → FilterProcessor → TransformProcessor → ConsoleSink

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

from abc import ABC, abstractmethod

class Animal(ABC):
    def __init__(self, name):
        self.name = name

    @abstractmethod
    def speak(self):
        pass

    @abstractmethod
    def move(self):
        pass

    def describe(self):
        print(f"{type(self).__name__}: {self.name} | Says: '{self.speak()}' | Moves: {self.move()}")

class Dog(Animal):
    def speak(self): return "Woof!"
    def move(self): return "runs on 4 legs"

class Cat(Animal):
    def speak(self): return "Meow!"
    def move(self): return "prowls silently"

class Bird(Animal):
    def speak(self): return "Tweet!"
    def move(self): return "flies with wings"

class Fish(Animal):
    def speak(self): return "..."
    def move(self): return "swims with fins"

# Verify abstract class can't be instantiated
try:
    a = Animal("test")
except TypeError as e:
    print(f"Correct! Cannot create Animal: {e}")

for animal in [Dog("Rex"), Cat("Luna"), Bird("Tweety"), Fish("Nemo")]:
    animal.describe()
"""

"""
# ---- Solution 2 ----

class StorageBackend(ABC):
    @abstractmethod
    def save(self, key, value): pass

    @abstractmethod
    def load(self, key): pass

    @abstractmethod
    def delete(self, key): pass

    @abstractmethod
    def exists(self, key): pass

    def save_many(self, data_dict):
        for key, value in data_dict.items():
            self.save(key, value)

    def load_many(self, keys):
        return {key: self.load(key) for key in keys}


class InMemoryStorage(StorageBackend):
    def __init__(self):
        self._store = {}

    def save(self, key, value):
        self._store[key] = value

    def load(self, key):
        return self._store.get(key)

    def delete(self, key):
        self._store.pop(key, None)

    def exists(self, key):
        return key in self._store


class FileStorage(StorageBackend):
    def __init__(self):
        self._store = {}  # simulated

    def save(self, key, value):
        print(f"Writing to disk: {key}")
        self._store[key] = value

    def load(self, key):
        print(f"Reading from disk: {key}")
        return self._store.get(key)

    def delete(self, key):
        print(f"Deleting file: {key}")
        self._store.pop(key, None)

    def exists(self, key):
        return key in self._store


data = {"user:1": {"name": "Alice"}, "user:2": {"name": "Bob"}}
for storage in [InMemoryStorage(), FileStorage()]:
    print(f"\\n=== {type(storage).__name__} ===")
    storage.save_many(data)
    result = storage.load_many(["user:1", "user:2", "user:3"])
    print(result)
    print(storage.exists("user:1"))
    storage.delete("user:1")
    print(storage.exists("user:1"))
"""

"""
# ---- Solution 3 ----

class NotificationService(ABC):
    @abstractmethod
    def send(self, recipient, subject, body): pass

    @abstractmethod
    def validate_recipient(self, recipient): pass

    @abstractmethod
    def get_channel_name(self): pass

    def broadcast(self, recipients, subject, body):
        sent = 0
        for r in recipients:
            if not self.validate_recipient(r):
                print(f"[{self.get_channel_name()}] Invalid recipient skipped: {r}")
                continue
            if self.send(r, subject, body):
                sent += 1
        print(f"Broadcast complete: {sent}/{len(recipients)} sent via {self.get_channel_name()}")
        return sent


class EmailService(NotificationService):
    def validate_recipient(self, r): return "@" in r and "." in r
    def get_channel_name(self): return "Email"
    def send(self, recipient, subject, body):
        print(f"Email → {recipient}: [{subject}] {body[:30]}...")
        return True

class SMSService(NotificationService):
    def validate_recipient(self, r): return r.isdigit() and len(r) == 10
    def get_channel_name(self): return "SMS"
    def send(self, recipient, subject, body):
        if len(body) > 160:
            print(f"SMS body too long ({len(body)} chars)")
            return False
        print(f"SMS → +{recipient}: {body[:30]}")
        return True

class SlackService(NotificationService):
    def __init__(self, workspace):
        self.workspace = workspace
    def validate_recipient(self, r): return r.startswith("#") or r.startswith("@")
    def get_channel_name(self): return f"Slack({self.workspace})"
    def send(self, recipient, subject, body):
        print(f"Slack → {self.workspace}/{recipient}: {subject}")
        return True


recipients_email = ["alice@test.com", "not_an_email", "bob@test.com", "also_invalid"]
EmailService().broadcast(recipients_email, "Hello", "This is a test email body.")

recipients_sms = ["1234567890", "123", "9876543210", "abc"]
SMSService().broadcast(recipients_sms, "OTP", "Your code is 123456")
"""
