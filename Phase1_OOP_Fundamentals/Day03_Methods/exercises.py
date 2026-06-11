"""
Day 3 Exercises: Instance, Class & Static Methods
===================================================
For each exercise, label your methods clearly with comments:
  # instance method
  # class method
  # static method
"""


# =============================================================================
# Exercise 1: Circle Class (Easy)
# =============================================================================
# Create a `Circle` class:
#   Class variable: pi = 3.14159
#
#   __init__(self, radius)
#   area(self)              → instance method, returns pi * r^2
#   circumference(self)     → instance method
#   from_diameter(diameter) → CLASS METHOD: creates a Circle from diameter
#   is_valid_radius(r)      → STATIC METHOD: returns True if r > 0
#   get_pi()                → CLASS METHOD: returns cls.pi
#
# Test: Create Circle(7), Circle.from_diameter(14)
#       Verify both have the same area.
#       Test is_valid_radius(-5) and is_valid_radius(3)

# --- Your code here ---


# =============================================================================
# Exercise 2: Date Class (Medium)
# =============================================================================
# Create a `Date` class (don't import datetime — build your own):
#
#   __init__(self, day, month, year)
#   display(self)               → prints "15 June 2024"
#   is_leap_year(self)          → instance method
#   from_string(date_str)       → CLASS METHOD: parses "15/06/2024" → Date(15, 6, 2024)
#   from_tuple(t)               → CLASS METHOD: takes (day, month, year) tuple
#   is_valid_date(d, m, y)      → STATIC METHOD: checks if date is valid
#                                  (day 1-31, month 1-12, basic validation)
#   days_in_month(month, year)  → STATIC METHOD: returns number of days in that month
#
# Test: Date(29, 2, 2024).display(), Date.from_string("25/12/2023").display()
#       Date.is_valid_date(31, 2, 2023)  → False (Feb has no 31st)

# --- Your code here ---


# =============================================================================
# Exercise 3: Logger (Medium)
# =============================================================================
# Create a `Logger` class for a simple logging system:
#
#   Class variables:
#     log_count = 0      (total messages logged)
#     LOG_LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR"]
#
#   __init__(self, name)   → logger has a name (e.g., "database", "auth")
#
#   log(self, level, message)   → instance method: prints "[LEVEL][name]: message"
#                                  increments log_count, only if level is valid
#   debug(self, message)        → instance method: calls log with "DEBUG"
#   info(self, message)         → instance method: calls log with "INFO"
#   error(self, message)        → instance method: calls log with "ERROR"
#
#   get_log_count()             → CLASS METHOD: returns total logs across all loggers
#   is_valid_level(level)       → STATIC METHOD: returns True if level in LOG_LEVELS
#   format_message(level, name, msg) → STATIC METHOD: returns formatted string
#
# Test with two loggers: "auth" and "database"
# Log several messages and show total log count.

# --- Your code here ---


# =============================================================================
# Exercise 4: Student Registry (Hard)
# =============================================================================
# Build a `Student` class for a school registry:
#
#   Class variables:
#     students = {}       # maps student_id → Student object
#     next_id  = 1000     # auto-increment ID
#
#   __init__(self, name, grade, gpa)
#       → assigns student_id from next_id, increments next_id
#       → registers self in students dict
#
#   promote(self)    → instance: increments grade (e.g., 9 → 10), prints message
#   update_gpa(self, gpa)  → instance: updates gpa, validates 0.0–4.0
#   show(self)       → instance: prints student details
#
#   find_by_id(student_id)   → CLASS METHOD: returns Student or None
#   find_by_name(name)       → CLASS METHOD: returns list of matching Students
#   get_all_students()       → CLASS METHOD: prints all students
#   top_students(n=3)        → CLASS METHOD: returns top N students by GPA
#
#   is_valid_gpa(gpa)        → STATIC METHOD: returns True if 0.0 <= gpa <= 4.0
#   letter_grade(gpa)        → STATIC METHOD: A(3.7+), B(3.0+), C(2.0+), D(1.0+), F
#
# Create 5 students, find by ID, find by name, show top 3.

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

class Circle:

    pi = 3.14159

    def __init__(self, radius):
        self.radius = radius

    # instance methods
    def area(self):
        return Circle.pi * self.radius ** 2

    def circumference(self):
        return 2 * Circle.pi * self.radius

    # class methods
    @classmethod
    def from_diameter(cls, diameter):
        return cls(diameter / 2)

    @classmethod
    def get_pi(cls):
        return cls.pi

    # static method
    @staticmethod
    def is_valid_radius(r):
        return r > 0


c1 = Circle(7)
c2 = Circle.from_diameter(14)

print(f"Circle(7) area:           {c1.area():.2f}")
print(f"Circle.from_diameter(14): {c2.area():.2f}")
print(f"Same area? {abs(c1.area() - c2.area()) < 0.001}")
print(Circle.is_valid_radius(-5))  # False
print(Circle.is_valid_radius(3))   # True
"""

"""
# ---- Solution 2 ----

class Date:

    MONTH_NAMES = ["", "January", "February", "March", "April", "May", "June",
                   "July", "August", "September", "October", "November", "December"]

    def __init__(self, day, month, year):
        self.day   = day
        self.month = month
        self.year  = year

    def display(self):
        print(f"{self.day} {Date.MONTH_NAMES[self.month]} {self.year}")

    def is_leap_year(self):
        y = self.year
        return (y % 4 == 0 and y % 100 != 0) or (y % 400 == 0)

    @classmethod
    def from_string(cls, date_str):
        day, month, year = date_str.split("/")
        return cls(int(day), int(month), int(year))

    @classmethod
    def from_tuple(cls, t):
        return cls(t[0], t[1], t[2])

    @staticmethod
    def days_in_month(month, year):
        days = [0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        if month == 2:
            is_leap = (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)
            return 29 if is_leap else 28
        return days[month]

    @staticmethod
    def is_valid_date(d, m, y):
        if m < 1 or m > 12:
            return False
        if d < 1 or d > Date.days_in_month(m, y):
            return False
        return True


Date(29, 2, 2024).display()
Date.from_string("25/12/2023").display()
print(Date.is_valid_date(31, 2, 2023))  # False
print(Date.days_in_month(2, 2024))      # 29
"""

"""
# ---- Solution 3 ----

class Logger:

    log_count  = 0
    LOG_LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR"]

    def __init__(self, name):
        self.name = name

    def log(self, level, message):
        if not Logger.is_valid_level(level):
            print(f"Invalid log level: {level}")
            return
        print(Logger.format_message(level, self.name, message))
        Logger.log_count += 1

    def debug(self, message):
        self.log("DEBUG", message)

    def info(self, message):
        self.log("INFO", message)

    def error(self, message):
        self.log("ERROR", message)

    @classmethod
    def get_log_count(cls):
        return cls.log_count

    @staticmethod
    def is_valid_level(level):
        return level in Logger.LOG_LEVELS

    @staticmethod
    def format_message(level, name, msg):
        return f"[{level}][{name}]: {msg}"


auth_log = Logger("auth")
db_log   = Logger("database")

auth_log.info("User Alice logged in")
auth_log.error("Failed login attempt for user Bob")
db_log.debug("Query executed in 12ms")
db_log.info("Connection pool initialized")
db_log.log("CRITICAL", "invalid level")

print(f"Total logs: {Logger.get_log_count()}")
"""

"""
# ---- Solution 4 ----

class Student:

    students = {}
    next_id  = 1000

    def __init__(self, name, grade, gpa):
        self.name       = name
        self.grade      = grade
        self.gpa        = gpa
        self.student_id = Student.next_id
        Student.students[Student.next_id] = self
        Student.next_id += 1

    def promote(self):
        self.grade += 1
        print(f"{self.name} promoted to grade {self.grade}")

    def update_gpa(self, gpa):
        if not Student.is_valid_gpa(gpa):
            print("Invalid GPA. Must be 0.0–4.0")
            return
        self.gpa = gpa

    def show(self):
        print(f"[{self.student_id}] {self.name} | Grade {self.grade} "
              f"| GPA: {self.gpa:.2f} ({Student.letter_grade(self.gpa)})")

    @classmethod
    def find_by_id(cls, student_id):
        return cls.students.get(student_id)

    @classmethod
    def find_by_name(cls, name):
        return [s for s in cls.students.values() if name.lower() in s.name.lower()]

    @classmethod
    def get_all_students(cls):
        for s in cls.students.values():
            s.show()

    @classmethod
    def top_students(cls, n=3):
        return sorted(cls.students.values(), key=lambda s: s.gpa, reverse=True)[:n]

    @staticmethod
    def is_valid_gpa(gpa):
        return 0.0 <= gpa <= 4.0

    @staticmethod
    def letter_grade(gpa):
        if gpa >= 3.7: return "A"
        if gpa >= 3.0: return "B"
        if gpa >= 2.0: return "C"
        if gpa >= 1.0: return "D"
        return "F"


s1 = Student("Alice Johnson", 11, 3.9)
s2 = Student("Bob Smith", 10, 3.2)
s3 = Student("Charlie Brown", 12, 2.8)
s4 = Student("Diana Prince", 11, 3.7)
s5 = Student("Eve Adams", 10, 1.5)

print("=== All Students ===")
Student.get_all_students()

print("\\n=== Find by ID 1002 ===")
found = Student.find_by_id(1002)
if found:
    found.show()

print("\\n=== Top 3 by GPA ===")
for s in Student.top_students(3):
    s.show()
"""
