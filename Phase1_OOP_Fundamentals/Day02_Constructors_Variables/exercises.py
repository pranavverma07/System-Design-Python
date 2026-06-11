"""
Day 2 Exercises: Constructors & Variables
==========================================
Use __init__ for all classes today. No manual attribute setting after creation.
"""


# =============================================================================
# Exercise 1: Rectangle (Easy)
# =============================================================================
# Create a `Rectangle` class with:
#   __init__(self, width, height)
#   area(self)       → returns width * height
#   perimeter(self)  → returns 2 * (width + height)
#   is_square(self)  → returns True if width == height
#   describe(self)   → prints "Rectangle: 5 x 3 | Area: 15 | Perimeter: 16"
#
# Create: Rectangle(5, 3) and Rectangle(4, 4). Test all methods.

# --- Your code here ---


# =============================================================================
# Exercise 2: Movie Ticket System (Medium)
# =============================================================================
# Create a `Movie` class with class variable `total_tickets_sold = 0`.
#
# __init__(self, title, price, seats_available)
# buy_ticket(self, quantity=1)  → sells tickets, updates total_tickets_sold
#                                  prints "X tickets sold for [title]"
#                                  if not enough seats: print "Not enough seats"
# show_status(self)             → prints movie info + seats left
# show_total_sold()             → CLASS METHOD or just access class var,
#                                  prints total tickets sold across all movies
#
# Create: Movie("Inception", 12, 100) and Movie("Dune", 15, 50)
# Sell 30 tickets for Inception, 20 for Dune, then try to sell 200 for Inception.
# Show total tickets sold.

# --- Your code here ---


# =============================================================================
# Exercise 3: Temperature Converter (Medium)
# =============================================================================
# Create a `Temperature` class with:
#   __init__(self, celsius)
#   to_fahrenheit(self)  → returns celsius * 9/5 + 32
#   to_kelvin(self)      → returns celsius + 273.15
#   is_freezing(self)    → returns True if celsius <= 0
#   is_boiling(self)     → returns True if celsius >= 100
#   describe(self)       → prints all info including F and K equivalents
#
# Also add a class variable `unit = "Celsius"` describing the base unit.
#
# Test with: 0°C, 100°C, 37°C (body temp), -10°C

# --- Your code here ---


# =============================================================================
# Exercise 4: Library Book with Copy Tracking (Hard)
# =============================================================================
# Create a `LibraryBook` class that:
#   - Has class variable `total_books = 0` (counts all book objects created)
#   - Has class variable `library_name = "City Public Library"`
#
#   __init__(self, title, author, copies)
#       → sets instance vars, increments total_books
#   checkout(self, borrower_name)
#       → if copies > 0: reduce copies, print confirmation, track borrower
#       → else: print "No copies available. You're on the waitlist."
#   return_book(self, borrower_name)
#       → if borrower_name is in borrowers: increase copies, print confirmation
#       → else: print "Error: borrower not found"
#   show_info(self)
#       → prints title, author, copies available, current borrowers
#
# Hint: Track borrowers in a list (instance variable initialized in __init__)
#
# Test scenario:
#   Create "Python Crash Course" (2 copies), "Clean Code" (1 copy)
#   Check out both copies of Python Crash Course to Alice and Bob
#   Try to check out a 3rd copy → waitlist
#   Return Alice's copy → now 1 copy available
#   Show total books in library system

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

class Rectangle:

    def __init__(self, width, height):
        self.width  = width
        self.height = height

    def area(self):
        return self.width * self.height

    def perimeter(self):
        return 2 * (self.width + self.height)

    def is_square(self):
        return self.width == self.height

    def describe(self):
        print(f"Rectangle: {self.width} x {self.height} | "
              f"Area: {self.area()} | Perimeter: {self.perimeter()}")


r1 = Rectangle(5, 3)
r2 = Rectangle(4, 4)

r1.describe()
print(f"Is square: {r1.is_square()}")
r2.describe()
print(f"Is square: {r2.is_square()}")
"""

"""
# ---- Solution 2 ----

class Movie:

    total_tickets_sold = 0

    def __init__(self, title, price, seats_available):
        self.title           = title
        self.price           = price
        self.seats_available = seats_available

    def buy_ticket(self, quantity=1):
        if quantity <= self.seats_available:
            self.seats_available   -= quantity
            Movie.total_tickets_sold += quantity
            print(f"{quantity} ticket(s) sold for '{self.title}'")
        else:
            print(f"Not enough seats for '{self.title}'. Available: {self.seats_available}")

    def show_status(self):
        print(f"'{self.title}' | Price: ${self.price} | Seats left: {self.seats_available}")

    def show_total_sold(self):
        print(f"Total tickets sold (all movies): {Movie.total_tickets_sold}")


m1 = Movie("Inception", 12, 100)
m2 = Movie("Dune", 15, 50)

m1.buy_ticket(30)
m2.buy_ticket(20)
m1.buy_ticket(200)

m1.show_status()
m2.show_status()
m1.show_total_sold()
"""

"""
# ---- Solution 3 ----

class Temperature:

    unit = "Celsius"

    def __init__(self, celsius):
        self.celsius = celsius

    def to_fahrenheit(self):
        return self.celsius * 9 / 5 + 32

    def to_kelvin(self):
        return self.celsius + 273.15

    def is_freezing(self):
        return self.celsius <= 0

    def is_boiling(self):
        return self.celsius >= 100

    def describe(self):
        print(f"{self.celsius}°C = {self.to_fahrenheit():.1f}°F = {self.to_kelvin():.2f}K "
              f"| Freezing: {self.is_freezing()} | Boiling: {self.is_boiling()}")


for temp in [0, 100, 37, -10]:
    t = Temperature(temp)
    t.describe()
"""

"""
# ---- Solution 4 ----

class LibraryBook:

    total_books  = 0
    library_name = "City Public Library"

    def __init__(self, title, author, copies):
        self.title     = title
        self.author    = author
        self.copies    = copies
        self.borrowers = []
        LibraryBook.total_books += 1

    def checkout(self, borrower_name):
        if self.copies > 0:
            self.copies -= 1
            self.borrowers.append(borrower_name)
            print(f"'{self.title}' checked out to {borrower_name}. Copies left: {self.copies}")
        else:
            print(f"No copies available for '{self.title}'. {borrower_name} added to waitlist.")

    def return_book(self, borrower_name):
        if borrower_name in self.borrowers:
            self.borrowers.remove(borrower_name)
            self.copies += 1
            print(f"'{self.title}' returned by {borrower_name}. Copies now: {self.copies}")
        else:
            print(f"Error: {borrower_name} not found in borrowers of '{self.title}'")

    def show_info(self):
        print(f"[{LibraryBook.library_name}]")
        print(f"  Title: {self.title}  |  Author: {self.author}")
        print(f"  Copies available: {self.copies}")
        print(f"  Borrowers: {self.borrowers if self.borrowers else 'None'}")


book1 = LibraryBook("Python Crash Course", "Eric Matthes", 2)
book2 = LibraryBook("Clean Code", "Robert Martin", 1)

book1.checkout("Alice")
book1.checkout("Bob")
book1.checkout("Charlie")   # waitlist

book1.return_book("Alice")
book1.show_info()

print(f"Total books in system: {LibraryBook.total_books}")
"""
