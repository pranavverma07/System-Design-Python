"""
Day 1 Exercises: Classes & Objects
====================================
Instructions:
  - Solve each exercise by writing code in the "Your code here" section.
  - Run the file after each exercise to test your output.
  - Only scroll to the SOLUTIONS section after you've genuinely tried.
"""


# =============================================================================
# Exercise 1: Book Class (Easy)
# =============================================================================
# Create a class called `Book` with these methods:
#   - display_info(self)  → prints title, author, and number of pages
#   - is_long(self)       → returns True if pages > 300, else False
#
# Create two Book objects:
#   Book 1: title="The Alchemist",  author="Paulo Coelho",    pages=208
#   Book 2: title="Harry Potter and the Goblet of Fire",
#            author="J.K. Rowling", pages=734
#
# Call display_info() and is_long() on both books.

# --- Your code here ---


# =============================================================================
# Exercise 2: Bank Account (Medium)
# =============================================================================
# Create a class called `BankAccount` with these methods:
#   - deposit(self, amount)                   → adds amount to balance
#   - withdraw(self, amount)                  → subtracts if sufficient, else prints error
#   - get_balance(self)                       → returns current balance
#   - transfer(self, other_account, amount)   → moves amount from self to other_account
#
# Steps:
#   1. Create account_a with balance = 1000
#   2. Create account_b with balance = 500
#   3. Deposit 200 to account_a
#   4. Withdraw 100 from account_b
#   5. Transfer 300 from account_a to account_b
#   6. Print final balances of both

# --- Your code here ---


# =============================================================================
# Exercise 3: Student Grade Tracker (Medium)
# =============================================================================
# Create a class called `Student` with:
#   - add_grade(self, subject, score)  → stores score (use a dict)
#   - get_average(self)                → returns average of all scores
#   - highest_score(self)              → returns (subject, score) of the best grade
#   - display_report(self)             → prints a formatted report card
#
# Test with:
#   Name: "Alice"
#   Grades: Math=85, Science=92, English=78, History=88

# --- Your code here ---


# =============================================================================
# Exercise 4: Traffic Light Simulator (Hard)
# =============================================================================
# Create a class called `TrafficLight` that simulates a real traffic light.
# The states cycle: red -> green -> yellow -> red -> ...
#
# Methods:
#   - next_state(self)  → advances to the next state in the cycle
#   - can_go(self)      → returns True only when state is "green"
#   - display(self)     → prints the current state with a visual label:
#                           "[RED]    STOP"
#                           "[GREEN]  GO"
#                           "[YELLOW] SLOW DOWN"
#
# Simulate the light starting at "red" going through 7 state changes.
# After each change, call display() and print can_go().

# --- Your code here ---


# =============================================================================
# SOLUTIONS — Try the exercises first before reading!
# =============================================================================

"""
# ---- Solution 1 ----

class Book:

    def display_info(self):
        print(f"Title:  {self.title}")
        print(f"Author: {self.author}")
        print(f"Pages:  {self.pages}")

    def is_long(self):
        return self.pages > 300


book1 = Book()
book1.title  = "The Alchemist"
book1.author = "Paulo Coelho"
book1.pages  = 208

book2 = Book()
book2.title  = "Harry Potter and the Goblet of Fire"
book2.author = "J.K. Rowling"
book2.pages  = 734

book1.display_info()
print(f"Is long? {book1.is_long()}")   # False
print()
book2.display_info()
print(f"Is long? {book2.is_long()}")   # True
"""

"""
# ---- Solution 2 ----

class BankAccount:

    def deposit(self, amount):
        self.balance += amount
        print(f"Deposited ${amount}. Balance: ${self.balance}")

    def withdraw(self, amount):
        if amount <= self.balance:
            self.balance -= amount
            print(f"Withdrew ${amount}. Balance: ${self.balance}")
        else:
            print(f"Insufficient funds. Balance: ${self.balance}")

    def get_balance(self):
        return self.balance

    def transfer(self, other_account, amount):
        if amount <= self.balance:
            self.withdraw(amount)
            other_account.deposit(amount)
        else:
            print("Transfer failed: insufficient funds")


account_a = BankAccount()
account_a.balance = 1000

account_b = BankAccount()
account_b.balance = 500

account_a.deposit(200)
account_b.withdraw(100)
account_a.transfer(account_b, 300)

print(f"Account A: ${account_a.get_balance()}")
print(f"Account B: ${account_b.get_balance()}")
"""

"""
# ---- Solution 3 ----

class Student:

    def add_grade(self, subject, score):
        self.grades[subject] = score

    def get_average(self):
        if not self.grades:
            return 0
        return sum(self.grades.values()) / len(self.grades)

    def highest_score(self):
        return max(self.grades.items(), key=lambda item: item[1])

    def display_report(self):
        print(f"=== Report Card: {self.name} ===")
        for subject, score in self.grades.items():
            print(f"  {subject:<12} {score}")
        print(f"  {'Average':<12} {self.get_average():.1f}")
        best_subject, best_score = self.highest_score()
        print(f"  Best: {best_subject} ({best_score})")


alice = Student()
alice.name   = "Alice"
alice.grades = {}
alice.add_grade("Math", 85)
alice.add_grade("Science", 92)
alice.add_grade("English", 78)
alice.add_grade("History", 88)
alice.display_report()
"""

"""
# ---- Solution 4 ----

class TrafficLight:

    def next_state(self):
        cycle = ["red", "green", "yellow"]
        idx = cycle.index(self.state)
        self.state = cycle[(idx + 1) % 3]

    def can_go(self):
        return self.state == "green"

    def display(self):
        labels = {
            "red":    "[RED]    STOP",
            "green":  "[GREEN]  GO",
            "yellow": "[YELLOW] SLOW DOWN",
        }
        print(labels[self.state])


light = TrafficLight()
light.state = "red"

for i in range(8):
    print(f"--- State {i+1} ---")
    light.display()
    print(f"Can go: {light.can_go()}")
    light.next_state()
"""
