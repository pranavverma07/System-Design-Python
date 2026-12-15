# Day 20: Library Management System — LLD

## Problem Statement

Design a Library Management System that supports:
- Adding books (each book can have multiple copies)
- Member registration with borrowing limits
- Borrowing and returning books
- Fine calculation for late returns
- Searching books by title, author, or ISBN

---

## Step 1 — Requirements Breakdown

**Functional Requirements:**
- Add books and track multiple copies
- Register members (each with a borrowing limit)
- Borrow a book copy → get a BorrowRecord
- Return a book → calculate fine if overdue
- Search by title, author, or ISBN
- Check which books a member currently has

**Non-Functional:**
- A member cannot borrow more than their limit
- Cannot borrow the same book twice simultaneously
- Fine = overdue days × daily fine rate

**Constraints:**
- Default borrow period: 14 days
- Default borrowing limit: 3 books
- Fine: Rs.5 per overdue day

---

## Step 2 — Entities → Classes

| Noun | Class or Attribute? |
|------|-------------------|
| Library | ✓ Class (Singleton) |
| Book | ✓ Class (catalog entry) |
| BookCopy | ✓ Class (physical item) |
| Member | ✓ Class |
| BorrowRecord | ✓ Class |
| BookStatus | Enum (AVAILABLE, BORROWED, RESERVED) |
| MemberStatus | Enum (ACTIVE, SUSPENDED) |
| ISBN | Attribute of Book |
| Due date | Attribute of BorrowRecord |

**Why separate Book and BookCopy?**
- `Book` = the title/author info (one entry per unique book)
- `BookCopy` = the physical copy on the shelf (multiple per book)
- This models reality: a library has 5 copies of "Clean Code"

---

## Step 3 — Relationships

```
Library
  ├── catalog: dict[ISBN → Book]
  ├── members: dict[member_id → Member]
  └── active_records: list[BorrowRecord]

Book
  └── copies: list[BookCopy]

BookCopy
  └── references → Book (parent)

Member
  └── active_borrows: list[BorrowRecord]

BorrowRecord
  ├── references → Member
  ├── references → BookCopy
  └── holds → borrow_date, due_date, return_date
```

---

## Step 4 — Core Methods

```
Library:
  add_book(book)                      → None
  add_copy(isbn, copy)                → None
  register_member(member)             → None
  borrow(member_id, isbn)             → BorrowRecord
  return_book(record_id)              → float (fine amount)
  search(query, by="title")           → list[Book]
  member_borrows(member_id)           → list[BorrowRecord]

Book:
  available_copies()                  → list[BookCopy]
  first_available()                   → BookCopy | None

Member:
  can_borrow()                        → bool
  has_borrowed(isbn)                  → bool

BorrowRecord:
  is_overdue()                        → bool
  overdue_days()                      → int
  calculate_fine()                    → float
```

---

## Step 5 — Design Patterns Used

| Pattern | Where | Why |
|---------|-------|-----|
| **Singleton** | Library | Single catalog/member store |
| **Factory** | MemberFactory | Create Regular/Premium members with different limits |
| **Strategy** | FineStrategy | Swap fine calculation rules |
| **Observer** | NotificationService | Notify member when reserved book becomes available |

---

## Complete Implementation

```python
from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta, date
from enum import Enum, auto
from typing import Optional
import uuid


# ─── Enums ───────────────────────────────────────────────────────────────────

class BookStatus(Enum):
    AVAILABLE = auto()
    BORROWED  = auto()
    RESERVED  = auto()


class MemberStatus(Enum):
    ACTIVE    = auto()
    SUSPENDED = auto()


class MemberTier(Enum):
    REGULAR  = "regular"
    PREMIUM  = "premium"
    STUDENT  = "student"


# ─── Fine Strategy ───────────────────────────────────────────────────────────

class FineStrategy(ABC):
    @abstractmethod
    def calculate(self, overdue_days: int) -> float:
        pass


class FlatFineStrategy(FineStrategy):
    def __init__(self, rate_per_day: float = 5.0):
        self._rate = rate_per_day

    def calculate(self, overdue_days: int) -> float:
        return max(overdue_days, 0) * self._rate


class CappedFineStrategy(FineStrategy):
    """Fine per day but capped at a maximum."""
    def __init__(self, rate_per_day: float = 5.0, cap: float = 200.0):
        self._rate = rate_per_day
        self._cap  = cap

    def calculate(self, overdue_days: int) -> float:
        return min(max(overdue_days, 0) * self._rate, self._cap)


# ─── BorrowRecord ─────────────────────────────────────────────────────────────

class BorrowRecord:
    def __init__(self, member: Member, copy: BookCopy,
                 loan_days: int = 14,
                 fine_strategy: Optional[FineStrategy] = None):
        self._record_id    = str(uuid.uuid4())[:8].upper()
        self._member       = member
        self._copy         = copy
        self._borrow_date  = date.today()
        self._due_date     = self._borrow_date + timedelta(days=loan_days)
        self._return_date: Optional[date] = None
        self._fine_strategy = fine_strategy or FlatFineStrategy()

    @property
    def record_id(self) -> str:
        return self._record_id

    @property
    def member(self) -> Member:
        return self._member

    @property
    def copy(self) -> BookCopy:
        return self._copy

    @property
    def due_date(self) -> date:
        return self._due_date

    @property
    def is_returned(self) -> bool:
        return self._return_date is not None

    def is_overdue(self) -> bool:
        check_date = self._return_date or date.today()
        return check_date > self._due_date

    def overdue_days(self) -> int:
        check_date = self._return_date or date.today()
        delta = check_date - self._due_date
        return max(delta.days, 0)

    def calculate_fine(self) -> float:
        return self._fine_strategy.calculate(self.overdue_days())

    def mark_returned(self) -> None:
        self._return_date = date.today()

    def __repr__(self):
        status = "RETURNED" if self.is_returned else "ACTIVE"
        return (f"BorrowRecord({self._record_id} | "
                f"{self._copy.book.title[:20]} | "
                f"Due: {self._due_date} | {status})")


# ─── BookCopy ─────────────────────────────────────────────────────────────────

class BookCopy:
    def __init__(self, copy_id: str, book: Book):
        self._copy_id = copy_id
        self._book    = book
        self._status  = BookStatus.AVAILABLE

    @property
    def copy_id(self) -> str:
        return self._copy_id

    @property
    def book(self) -> Book:
        return self._book

    @property
    def status(self) -> BookStatus:
        return self._status

    @property
    def is_available(self) -> bool:
        return self._status == BookStatus.AVAILABLE

    def mark_borrowed(self) -> None:
        self._status = BookStatus.BORROWED

    def mark_available(self) -> None:
        self._status = BookStatus.AVAILABLE

    def __repr__(self):
        return f"Copy({self._copy_id}, {self._status.name})"


# ─── Book ─────────────────────────────────────────────────────────────────────

class Book:
    def __init__(self, isbn: str, title: str, author: str, genre: str = ""):
        self._isbn   = isbn
        self._title  = title
        self._author = author
        self._genre  = genre
        self._copies: list[BookCopy] = []

    @property
    def isbn(self) -> str:
        return self._isbn

    @property
    def title(self) -> str:
        return self._title

    @property
    def author(self) -> str:
        return self._author

    @property
    def genre(self) -> str:
        return self._genre

    def add_copy(self, copy: BookCopy) -> None:
        self._copies.append(copy)

    def available_copies(self) -> list[BookCopy]:
        return [c for c in self._copies if c.is_available]

    def first_available(self) -> Optional[BookCopy]:
        avail = self.available_copies()
        return avail[0] if avail else None

    def total_copies(self) -> int:
        return len(self._copies)

    def available_count(self) -> int:
        return len(self.available_copies())

    def __repr__(self):
        return (f"Book(\"{self._title}\" by {self._author} | "
                f"ISBN: {self._isbn} | "
                f"{self.available_count()}/{self.total_copies()} available)")


# ─── Member ───────────────────────────────────────────────────────────────────

class Member:
    BORROW_LIMITS = {
        MemberTier.STUDENT:  3,
        MemberTier.REGULAR:  5,
        MemberTier.PREMIUM: 10,
    }

    def __init__(self, member_id: str, name: str, email: str,
                 tier: MemberTier = MemberTier.REGULAR):
        self._member_id     = member_id
        self._name          = name
        self._email         = email
        self._tier          = tier
        self._status        = MemberStatus.ACTIVE
        self._active_borrows: list[BorrowRecord] = []

    @property
    def member_id(self) -> str:
        return self._member_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def email(self) -> str:
        return self._email

    @property
    def tier(self) -> MemberTier:
        return self._tier

    @property
    def status(self) -> MemberStatus:
        return self._status

    @property
    def borrow_limit(self) -> int:
        return self.BORROW_LIMITS[self._tier]

    @property
    def active_borrows(self) -> list[BorrowRecord]:
        return list(self._active_borrows)

    def can_borrow(self) -> bool:
        return (self._status == MemberStatus.ACTIVE and
                len(self._active_borrows) < self.borrow_limit)

    def has_borrowed(self, isbn: str) -> bool:
        return any(r.copy.book.isbn == isbn for r in self._active_borrows)

    def add_record(self, record: BorrowRecord) -> None:
        self._active_borrows.append(record)

    def remove_record(self, record: BorrowRecord) -> None:
        self._active_borrows = [r for r in self._active_borrows
                                if r.record_id != record.record_id]

    def suspend(self) -> None:
        self._status = MemberStatus.SUSPENDED

    def activate(self) -> None:
        self._status = MemberStatus.ACTIVE

    def __repr__(self):
        return (f"Member({self._member_id} | {self._name} | "
                f"{self._tier.value} | {self._status.name} | "
                f"{len(self._active_borrows)}/{self.borrow_limit} borrowed)")


# ─── Notification (Observer) ──────────────────────────────────────────────────

class LibraryObserver(ABC):
    @abstractmethod
    def on_book_returned(self, book: Book) -> None:
        pass

    @abstractmethod
    def on_overdue(self, record: BorrowRecord) -> None:
        pass


class ConsoleNotifier(LibraryObserver):
    def on_book_returned(self, book: Book) -> None:
        print(f"[NOTIFY] '{book.title}' is now available ({book.available_count()} copies)")

    def on_overdue(self, record: BorrowRecord) -> None:
        print(f"[NOTIFY] OVERDUE: {record.member.name} owes Rs.{record.calculate_fine():.2f} "
              f"for '{record.copy.book.title}'")


# ─── Library (Singleton) ──────────────────────────────────────────────────────

class Library:
    _instance: Optional[Library] = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, name: str = "City Library",
                 fine_strategy: Optional[FineStrategy] = None,
                 loan_days: int = 14):
        if hasattr(self, "_initialized"):
            return
        self._name           = name
        self._loan_days      = loan_days
        self._fine_strategy  = fine_strategy or FlatFineStrategy()
        self._catalog:  dict[str, Book]   = {}  # isbn → Book
        self._members:  dict[str, Member] = {}  # member_id → Member
        self._records:  dict[str, BorrowRecord] = {}  # record_id → BorrowRecord
        self._observers: list[LibraryObserver] = [ConsoleNotifier()]
        self._copy_counter = 0
        self._initialized  = True

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    # ── Book management ──────────────────────────────
    def add_book(self, book: Book) -> None:
        self._catalog[book.isbn] = book
        print(f"[CATALOG] Added: {book}")

    def add_copies(self, isbn: str, count: int = 1) -> None:
        book = self._get_book(isbn)
        for _ in range(count):
            self._copy_counter += 1
            copy_id = f"COPY{self._copy_counter:04d}"
            copy    = BookCopy(copy_id, book)
            book.add_copy(copy)
        print(f"[CATALOG] Added {count} copy/copies of '{book.title}'")

    # ── Member management ────────────────────────────
    def register_member(self, member: Member) -> None:
        self._members[member.member_id] = member
        print(f"[MEMBER] Registered: {member}")

    # ── Borrow / Return ───────────────────────────────
    def borrow(self, member_id: str, isbn: str) -> BorrowRecord:
        member = self._get_member(member_id)
        book   = self._get_book(isbn)

        if not member.can_borrow():
            if member.status == MemberStatus.SUSPENDED:
                raise RuntimeError(f"{member.name}'s account is suspended")
            raise RuntimeError(
                f"{member.name} has reached the borrowing limit "
                f"({member.borrow_limit} books)"
            )

        if member.has_borrowed(isbn):
            raise RuntimeError(f"{member.name} already has a copy of '{book.title}'")

        copy = book.first_available()
        if copy is None:
            raise RuntimeError(f"No available copies of '{book.title}'")

        copy.mark_borrowed()
        record = BorrowRecord(member, copy, self._loan_days, self._fine_strategy)
        member.add_record(record)
        self._records[record.record_id] = record

        print(f"[BORROW] {member.name} borrowed '{book.title}' | "
              f"Due: {record.due_date} | Record: {record.record_id}")
        return record

    def return_book(self, record_id: str) -> float:
        record = self._records.get(record_id)
        if not record:
            raise ValueError(f"Record {record_id} not found")
        if record.is_returned:
            raise RuntimeError(f"Record {record_id} already closed")

        record.mark_returned()
        record.copy.mark_available()
        record.member.remove_record(record)

        fine = record.calculate_fine()
        book = record.copy.book

        print(f"[RETURN] '{book.title}' returned by {record.member.name} | "
              f"Fine: Rs.{fine:.2f}")

        for obs in self._observers:
            obs.on_book_returned(book)

        return fine

    # ── Search ────────────────────────────────────────
    def search(self, query: str, by: str = "title") -> list[Book]:
        query = query.lower()
        results = []
        for book in self._catalog.values():
            target = getattr(book, by, "").lower()
            if query in target:
                results.append(book)
        return results

    def member_borrows(self, member_id: str) -> list[BorrowRecord]:
        member = self._get_member(member_id)
        return member.active_borrows

    # ── Overdue check ─────────────────────────────────
    def check_overdues(self) -> None:
        for record in self._records.values():
            if not record.is_returned and record.is_overdue():
                for obs in self._observers:
                    obs.on_overdue(record)

    # ── Status ────────────────────────────────────────
    def status(self) -> None:
        print(f"\n{'=' * 50}")
        print(f"  {self._name}")
        print(f"{'=' * 50}")
        print(f"  Books in catalog : {len(self._catalog)}")
        print(f"  Registered members: {len(self._members)}")
        active = sum(1 for r in self._records.values() if not r.is_returned)
        print(f"  Active borrows   : {active}")
        print(f"\n  Catalog:")
        for book in self._catalog.values():
            print(f"    {book}")
        print(f"{'=' * 50}\n")

    # ── Helpers ───────────────────────────────────────
    def _get_book(self, isbn: str) -> Book:
        book = self._catalog.get(isbn)
        if not book:
            raise ValueError(f"Book with ISBN '{isbn}' not found in catalog")
        return book

    def _get_member(self, member_id: str) -> Member:
        member = self._members.get(member_id)
        if not member:
            raise ValueError(f"Member '{member_id}' not found")
        return member


# ─── Demo ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Setup library
    Library.reset()
    lib = Library("Central City Library", loan_days=14)

    # Add books
    b1 = Book("978-0-13-468599-1", "Clean Code",        "Robert C. Martin", "Programming")
    b2 = Book("978-0-20-163361-0", "Design Patterns",   "Gang of Four",     "Programming")
    b3 = Book("978-0-13-235088-4", "The Pragmatic Programmer", "Hunt & Thomas", "Programming")

    lib.add_book(b1);  lib.add_copies("978-0-13-468599-1", 3)
    lib.add_book(b2);  lib.add_copies("978-0-20-163361-0", 2)
    lib.add_book(b3);  lib.add_copies("978-0-13-235088-4", 1)

    # Register members
    alice = Member("M001", "Alice",   "alice@mail.com",   MemberTier.PREMIUM)
    bob   = Member("M002", "Bob",     "bob@mail.com",     MemberTier.REGULAR)
    carol = Member("M003", "Carol",   "carol@mail.com",   MemberTier.STUDENT)

    lib.register_member(alice)
    lib.register_member(bob)
    lib.register_member(carol)

    lib.status()

    # Borrow
    r1 = lib.borrow("M001", "978-0-13-468599-1")   # Alice borrows Clean Code
    r2 = lib.borrow("M002", "978-0-13-468599-1")   # Bob borrows Clean Code (2nd copy)
    r3 = lib.borrow("M001", "978-0-20-163361-0")   # Alice borrows Design Patterns

    # Try duplicate borrow
    try:
        lib.borrow("M001", "978-0-13-468599-1")
    except RuntimeError as e:
        print(f"Expected error: {e}")

    # Return
    fine = lib.return_book(r1.record_id)
    print(f"Alice's fine: Rs.{fine:.2f}")

    # Search
    print("\n--- Search: 'clean' by title ---")
    for book in lib.search("clean", by="title"):
        print(f"  {book}")

    print("\n--- Search: 'robert' by author ---")
    for book in lib.search("robert", by="author"):
        print(f"  {book}")

    lib.status()
```

---

## Key Design Decisions

### Why separate Book and BookCopy?
`Book` stores metadata (title, author, ISBN) — shared across all copies. `BookCopy` tracks the physical state (available/borrowed) of each individual item. Without this split, you'd have to duplicate title/author for every copy.

### Why per-member borrow records on Member?
Fast `can_borrow()` and `has_borrowed()` checks without scanning all records. The Member is the natural owner of its active borrows.

### Why Observer for notifications?
The Library shouldn't know about console output, email, or SMS. Injecting observers means you can swap `ConsoleNotifier` for `EmailNotifier` or `SMSNotifier` without touching the core logic.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase3_LLD/Day20_Library_Management
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up

**Day 21: Hotel Booking System** — Rooms, reservations, check-in/check-out, room service, and billing.
