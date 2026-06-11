"""
Day 9 Exercises: Magic / Dunder Methods
=========================================
For each class, implement the magic methods listed.
Test by using the operators directly — don't call __add__ manually, use +.
"""


# =============================================================================
# Exercise 1: Fraction Class (Easy)
# =============================================================================
# Create a `Fraction` class representing p/q:
#   __init__(self, numerator, denominator)
#       → auto-reduce using GCD (implement gcd as a static method)
#       → raise ValueError if denominator is 0
#   __str__(self)   → "3/4"
#   __repr__(self)  → "Fraction(3, 4)"
#   __add__(self, other)   → returns new Fraction
#   __sub__(self, other)   → returns new Fraction
#   __mul__(self, other)   → returns new Fraction
#   __truediv__(self, other) → returns new Fraction (multiply by reciprocal)
#   __eq__(self, other)    → True if equivalent (3/6 == 1/2)
#   __lt__(self, other)    → compare value
#   __float__(self)        → returns decimal value
#
# Test: Fraction(1,2) + Fraction(1,3), Fraction(3,4) * Fraction(2,3)
# Verify Fraction(2,4) == Fraction(1,2)

# --- Your code here ---


# =============================================================================
# Exercise 2: Shopping Cart (Medium)
# =============================================================================
# Create a `Cart` and `CartItem` class:
#
# CartItem:
#   __init__(self, name, price, quantity)
#   __str__(self)  → "Laptop x2 @ $999.00 = $1998.00"
#   __repr__(self) → same as __str__
#   __eq__(self, other)  → same name and price
#
# Cart:
#   __init__(self)
#   add_item(self, item)   → adds CartItem
#   __len__(self)          → number of unique items
#   __getitem__(self, i)   → cart[i] returns CartItem
#   __contains__(self, name) → "Laptop" in cart → True if item with that name exists
#   __iter__(self)         → iterate over items
#   __str__(self)          → multi-line cart summary with total
#   __iadd__(self, item)   → cart += item  (adds CartItem, returns self)
#   total(self)            → returns sum of all item totals
#
# Test: add items, use "in" check, iterate, print cart, use +=

# --- Your code here ---


# =============================================================================
# Exercise 3: Matrix (Medium)
# =============================================================================
# Create a `Matrix` class for 2D matrix math:
#   __init__(self, rows)  → rows is a list of lists, e.g. [[1,2],[3,4]]
#   __str__(self)         → pretty-print:
#                           | 1  2 |
#                           | 3  4 |
#   __repr__(self)        → "Matrix([[1,2],[3,4]])"
#   __add__(self, other)  → element-wise addition
#   __sub__(self, other)  → element-wise subtraction
#   __mul__(self, other)  → if other is int/float: scalar multiply
#                           if other is Matrix: matrix multiplication
#   __eq__(self, other)   → all elements equal
#   __getitem__(self, i)  → returns row i
#   shape(self)           → returns (rows, cols) tuple — as a property
#   transpose(self)       → returns new Matrix (rows become cols)
#
# Test: 2x2 matrix addition, multiplication, transpose

# --- Your code here ---


# =============================================================================
# Exercise 4: File-like Context Manager (Hard)
# =============================================================================
# Build a `LogFile` class that mimics a file-like context manager:
#
#   __init__(self, filename, mode="w")
#       → mode: "w" (write/overwrite), "a" (append)
#       → stores lines in a list (simulating a file)
#
#   __enter__(self)   → "opens" the file, returns self
#   __exit__(self, exc_type, exc_val, exc_tb)
#       → "closes" the file (prints "Closed: {filename}")
#       → if exception occurred: log it and return False (don't suppress)
#
#   write(self, text)   → appends text to internal buffer
#   writeline(self, text) → appends text + newline
#   read(self)          → returns all content as a string
#   __iter__(self)      → iterate line by line
#   __len__(self)       → number of lines
#   __contains__(self, text)  → text in file content
#
#   Also build a `LogManager` class:
#     __init__(self)
#     __call__(self, filename, mode="w")  → returns a LogFile context manager
#
# Test:
#   log = LogManager()
#   with log("app.log") as f:
#       f.writeline("Application started")
#       f.writeline("Processing request")
#       print(len(f))          # 2
#       print("started" in f)  # True
#       for line in f: print(line.strip())

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

from math import gcd

class Fraction:
    def __init__(self, numerator, denominator):
        if denominator == 0:
            raise ValueError("Denominator cannot be zero")
        common = gcd(abs(numerator), abs(denominator))
        sign = -1 if (numerator < 0) ^ (denominator < 0) else 1
        self.num = sign * abs(numerator) // common
        self.den = abs(denominator) // common

    def __str__(self):
        return f"{self.num}/{self.den}"

    def __repr__(self):
        return f"Fraction({self.num}, {self.den})"

    def __add__(self, other):
        return Fraction(self.num * other.den + other.num * self.den,
                        self.den * other.den)

    def __sub__(self, other):
        return Fraction(self.num * other.den - other.num * self.den,
                        self.den * other.den)

    def __mul__(self, other):
        return Fraction(self.num * other.num, self.den * other.den)

    def __truediv__(self, other):
        return self * Fraction(other.den, other.num)

    def __eq__(self, other):
        return self.num == other.num and self.den == other.den

    def __lt__(self, other):
        return self.num * other.den < other.num * self.den

    def __float__(self):
        return self.num / self.den

f1 = Fraction(1, 2)
f2 = Fraction(1, 3)
f3 = Fraction(2, 4)

print(f1 + f2)         # 5/6
print(f1 * Fraction(3, 4))  # 3/8
print(f1 == f3)        # True (both reduce to 1/2)
print(float(f1))       # 0.5
print(sorted([Fraction(3,4), Fraction(1,2), Fraction(2,3)]))
"""

"""
# ---- Solution 2 ----

class CartItem:
    def __init__(self, name, price, quantity=1):
        self.name     = name
        self.price    = price
        self.quantity = quantity

    def total(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.name} x{self.quantity} @ ${self.price:.2f} = ${self.total():.2f}"

    def __repr__(self):
        return str(self)

    def __eq__(self, other):
        return self.name == other.name and self.price == other.price


class Cart:
    def __init__(self):
        self._items = []

    def add_item(self, item):
        self._items.append(item)

    def total(self):
        return sum(item.total() for item in self._items)

    def __len__(self):
        return len(self._items)

    def __getitem__(self, i):
        return self._items[i]

    def __contains__(self, name):
        return any(item.name == name for item in self._items)

    def __iter__(self):
        return iter(self._items)

    def __iadd__(self, item):
        self.add_item(item)
        return self

    def __str__(self):
        lines = ["=== Shopping Cart ==="]
        for item in self._items:
            lines.append(f"  {item}")
        lines.append(f"  TOTAL: ${self.total():.2f}")
        return "\\n".join(lines)


cart = Cart()
cart += CartItem("Laptop", 999.99, 1)
cart += CartItem("Mouse", 29.99, 2)
cart += CartItem("HDMI Cable", 9.99, 3)

print(cart)
print(f"Items: {len(cart)}")
print(f"'Laptop' in cart: {'Laptop' in cart}")
print(f"'Keyboard' in cart: {'Keyboard' in cart}")
print("\\nIterating:")
for item in cart:
    print(f"  {item.name}")
"""

"""
# ---- Solution 3 ----

class Matrix:
    def __init__(self, rows):
        self._rows = rows

    @property
    def shape(self):
        return (len(self._rows), len(self._rows[0]))

    def __str__(self):
        lines = []
        for row in self._rows:
            formatted = "  ".join(f"{v:4}" for v in row)
            lines.append(f"| {formatted} |")
        return "\\n".join(lines)

    def __repr__(self):
        return f"Matrix({self._rows})"

    def __getitem__(self, i):
        return self._rows[i]

    def __eq__(self, other):
        return self._rows == other._rows

    def __add__(self, other):
        r, c = self.shape
        return Matrix([[self._rows[i][j] + other._rows[i][j]
                        for j in range(c)] for i in range(r)])

    def __sub__(self, other):
        r, c = self.shape
        return Matrix([[self._rows[i][j] - other._rows[i][j]
                        for j in range(c)] for i in range(r)])

    def __mul__(self, other):
        if isinstance(other, (int, float)):
            return Matrix([[v * other for v in row] for row in self._rows])
        r1, c1 = self.shape
        r2, c2 = other.shape
        assert c1 == r2, "Incompatible shapes"
        result = [[sum(self._rows[i][k] * other._rows[k][j] for k in range(c1))
                   for j in range(c2)] for i in range(r1)]
        return Matrix(result)

    def transpose(self):
        r, c = self.shape
        return Matrix([[self._rows[j][i] for j in range(r)] for i in range(c)])


m1 = Matrix([[1, 2], [3, 4]])
m2 = Matrix([[5, 6], [7, 8]])

print("M1:"); print(m1)
print("M2:"); print(m2)
print("M1 + M2:"); print(m1 + m2)
print("M1 * M2:"); print(m1 * m2)
print("M1 * 2:"); print(m1 * 2)
print("M1 transposed:"); print(m1.transpose())
"""

"""
# ---- Solution 4 ----

class LogFile:
    def __init__(self, filename, mode="w"):
        self.filename = filename
        self.mode     = mode
        self._lines   = []
        self._open    = False

    def __enter__(self):
        print(f"Opening '{self.filename}' in mode '{self.mode}'")
        self._open = True
        if self.mode == "w":
            self._lines = []
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._open = False
        print(f"Closed: {self.filename}")
        if exc_type:
            print(f"Exception during file operation: {exc_val}")
        return False

    def write(self, text):
        self._lines.append(text)

    def writeline(self, text):
        self._lines.append(text + "\\n")

    def read(self):
        return "".join(self._lines)

    def __iter__(self):
        return iter(self._lines)

    def __len__(self):
        return len(self._lines)

    def __contains__(self, text):
        return text in self.read()


class LogManager:
    def __call__(self, filename, mode="w"):
        return LogFile(filename, mode)


log = LogManager()

with log("app.log") as f:
    f.writeline("Application started")
    f.writeline("Processing request")
    f.writeline("Request completed")
    print(f"Lines: {len(f)}")
    print(f"'started' in file: {'started' in f}")
    print("--- Contents ---")
    for line in f:
        print(line.strip())
"""
