"""
Day 7 Exercises: Polymorphism & Duck Typing
=============================================
For each exercise, write ONE function/loop that works with ALL your different
types through a shared interface. That is the goal of polymorphism.
"""


# =============================================================================
# Exercise 1: Shape Area Calculator (Easy)
# =============================================================================
# Create: Circle, Rectangle, Triangle — each with:
#   area(self)       → unique formula per shape
#   perimeter(self)  → unique formula per shape
#   describe(self)   → prints shape name, area, perimeter
#
# Write a function `print_all_shapes(shapes)` that takes a list of ANY shapes
# and calls describe() on each — without any isinstance() checks.
#
# Test with a mixed list of all three shape types.

# --- Your code here ---


# =============================================================================
# Exercise 2: Report Generator (Medium)
# =============================================================================
# Design a report generation system with duck typing (no shared parent class):
#
#   PDFReport
#     generate(self, data)   → prints "Generating PDF: {data}"
#     save(self, filename)   → prints "Saving as {filename}.pdf"
#     format_name(self)      → returns "PDF"
#
#   ExcelReport
#     generate(self, data)   → prints "Generating Excel spreadsheet: {data}"
#     save(self, filename)   → prints "Saving as {filename}.xlsx"
#     format_name(self)      → returns "Excel"
#
#   HTMLReport
#     generate(self, data)   → prints "Rendering HTML: {data}"
#     save(self, filename)   → prints "Saving as {filename}.html"
#     format_name(self)      → returns "HTML"
#
# Write function `export_report(reporter, data, filename)` that:
#   1. Calls reporter.generate(data)
#   2. Calls reporter.save(filename)
#   3. Prints "Report exported as {reporter.format_name()}"
#
# No isinstance() check allowed! Duck typing only.
# Test with all three report types.

# --- Your code here ---


# =============================================================================
# Exercise 3: Sorting with Polymorphism (Medium)
# =============================================================================
# Create a `Product` class:
#   __init__(self, name, price, rating)
#   __str__(self)   → "ProductName ($price, ★rating)"
#   __repr__(self)  → same as __str__
#   __lt__(self, other)  → compares by price
#   __eq__(self, other)  → True if same name AND price
#
# Create a `Movie` class:
#   __init__(self, title, year, rating)
#   __str__(self)  → "Title (year) ★rating"
#   __repr__(self) → same
#   __lt__(self, other)  → compares by rating (higher is better)
#
# Create 5 Products and 5 Movies.
# Use sorted() on each list — it works because of __lt__!
# Find the "best" product and movie using max().
# Find cheapest product using min().

# --- Your code here ---


# =============================================================================
# Exercise 4: Polymorphic Logging System (Hard)
# =============================================================================
# Build a flexible logging system using duck typing:
#
#   ConsoleLogger
#     log(self, level, message)  → prints "[LEVEL] message" to console
#     flush(self)                → prints "Console: no flush needed"
#
#   FileLogger
#     __init__(self, filename)
#     log(self, level, message)  → stores messages in a list (simulate file write)
#     flush(self)                → prints all stored messages and clears list
#     get_contents(self)         → returns all stored messages
#
#   DatabaseLogger
#     __init__(self, db_name)
#     log(self, level, message)  → "INSERT INTO logs: [{level}] {message}"
#     flush(self)                → "COMMIT to {db_name}"
#
#   MultiLogger (duck typing — no inheritance from a Logger base)
#     __init__(self, *loggers)   → stores list of loggers
#     log(self, level, message)  → calls log() on ALL loggers
#     flush(self)                → calls flush() on ALL loggers
#
# Write function `run_app(logger)` that logs several messages at different
# levels, then flushes. Call it with:
#   1. ConsoleLogger
#   2. FileLogger
#   3. MultiLogger(ConsoleLogger(), FileLogger("app.log"))

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

import math

class Circle:
    def __init__(self, radius):
        self.radius = radius
    def area(self):
        return math.pi * self.radius ** 2
    def perimeter(self):
        return 2 * math.pi * self.radius
    def describe(self):
        print(f"Circle(r={self.radius}) | Area: {self.area():.2f} | Perimeter: {self.perimeter():.2f}")

class Rectangle:
    def __init__(self, w, h):
        self.w, self.h = w, h
    def area(self):
        return self.w * self.h
    def perimeter(self):
        return 2 * (self.w + self.h)
    def describe(self):
        print(f"Rectangle({self.w}x{self.h}) | Area: {self.area():.2f} | Perimeter: {self.perimeter():.2f}")

class Triangle:
    def __init__(self, a, b, c):
        self.a, self.b, self.c = a, b, c
    def area(self):
        s = (self.a + self.b + self.c) / 2
        return math.sqrt(s * (s-self.a) * (s-self.b) * (s-self.c))
    def perimeter(self):
        return self.a + self.b + self.c
    def describe(self):
        print(f"Triangle({self.a},{self.b},{self.c}) | Area: {self.area():.2f} | Perimeter: {self.perimeter():.2f}")

def print_all_shapes(shapes):
    for shape in shapes:
        shape.describe()

shapes = [Circle(5), Rectangle(4, 6), Triangle(3, 4, 5), Circle(2), Rectangle(7, 2)]
print_all_shapes(shapes)
print(f"Total area: {sum(s.area() for s in shapes):.2f}")
"""

"""
# ---- Solution 2 ----

class PDFReport:
    def generate(self, data):
        print(f"Generating PDF: {data}")
    def save(self, filename):
        print(f"Saving as {filename}.pdf")
    def format_name(self):
        return "PDF"

class ExcelReport:
    def generate(self, data):
        print(f"Generating Excel spreadsheet: {data}")
    def save(self, filename):
        print(f"Saving as {filename}.xlsx")
    def format_name(self):
        return "Excel"

class HTMLReport:
    def generate(self, data):
        print(f"Rendering HTML: {data}")
    def save(self, filename):
        print(f"Saving as {filename}.html")
    def format_name(self):
        return "HTML"

def export_report(reporter, data, filename):
    reporter.generate(data)
    reporter.save(filename)
    print(f"Report exported as {reporter.format_name()}\\n")

for reporter in [PDFReport(), ExcelReport(), HTMLReport()]:
    export_report(reporter, "Q4 Sales Report", "q4_report")
"""

"""
# ---- Solution 3 ----

class Product:
    def __init__(self, name, price, rating):
        self.name   = name
        self.price  = price
        self.rating = rating
    def __str__(self):
        return f"{self.name} (${self.price}, ★{self.rating})"
    def __repr__(self):
        return str(self)
    def __lt__(self, other):
        return self.price < other.price
    def __eq__(self, other):
        return self.name == other.name and self.price == other.price

class Movie:
    def __init__(self, title, year, rating):
        self.title  = title
        self.year   = year
        self.rating = rating
    def __str__(self):
        return f"{self.title} ({self.year}) ★{self.rating}"
    def __repr__(self):
        return str(self)
    def __lt__(self, other):
        return self.rating < other.rating

products = [
    Product("Laptop", 999, 4.5), Product("Mouse", 29, 4.2),
    Product("Monitor", 399, 4.7), Product("Keyboard", 79, 4.0),
    Product("Headset", 149, 4.6),
]
movies = [
    Movie("Inception", 2010, 8.8), Movie("Dune", 2021, 8.0),
    Movie("Interstellar", 2014, 8.6), Movie("Oppenheimer", 2023, 8.5),
    Movie("The Matrix", 1999, 8.7),
]

print("Products sorted by price:", sorted(products))
print("Cheapest:", min(products))
print("Most expensive:", max(products))
print("\\nMovies sorted by rating:", sorted(movies))
print("Best movie:", max(movies))
"""

"""
# ---- Solution 4 ----

class ConsoleLogger:
    def log(self, level, message):
        print(f"[{level}] {message}")
    def flush(self):
        print("Console: no flush needed")

class FileLogger:
    def __init__(self, filename):
        self.filename = filename
        self._buffer  = []
    def log(self, level, message):
        self._buffer.append(f"[{level}] {message}")
    def flush(self):
        print(f"--- Writing to {self.filename} ---")
        for line in self._buffer:
            print(f"  {line}")
        self._buffer.clear()
    def get_contents(self):
        return self._buffer[:]

class DatabaseLogger:
    def __init__(self, db_name):
        self.db_name = db_name
    def log(self, level, message):
        print(f"INSERT INTO logs: [{level}] {message}")
    def flush(self):
        print(f"COMMIT to {self.db_name}")

class MultiLogger:
    def __init__(self, *loggers):
        self.loggers = loggers
    def log(self, level, message):
        for logger in self.loggers:
            logger.log(level, message)
    def flush(self):
        for logger in self.loggers:
            logger.flush()

def run_app(logger):
    logger.log("INFO",    "Application started")
    logger.log("DEBUG",   "Connecting to database")
    logger.log("WARNING", "High memory usage detected")
    logger.log("ERROR",   "Failed to send email")
    logger.flush()

print("=== Console ===")
run_app(ConsoleLogger())

print("\\n=== File ===")
run_app(FileLogger("app.log"))

print("\\n=== Multi ===")
run_app(MultiLogger(ConsoleLogger(), FileLogger("app.log")))
"""
