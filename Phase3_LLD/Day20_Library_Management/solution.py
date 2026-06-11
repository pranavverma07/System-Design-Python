"""
Day 20: Library Management System — Complete Solution
=====================================================
Patterns used: Singleton, Strategy (fine), Observer (notifications)
Run this file directly to see the demo.
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import date, timedelta
from enum import Enum, auto
from typing import Optional
import uuid


# =============================================================================
# Enums
# =============================================================================

class BookStatus(Enum):
    AVAILABLE = auto()
    BORROWED  = auto()
    RESERVED  = auto()


class MemberStatus(Enum):
    ACTIVE    = auto()
    SUSPENDED = auto()


class MemberTier(Enum):
    STUDENT  = "student"
    REGULAR  = "regular"
    PREMIUM  = "premium"


# =============================================================================
# Fine Strategy
# =============================================================================

class FineStrategy(ABC):
    @abstractmethod
    def calculate(self, overdue_days: int) -> float:
        pass


class FlatFineStrategy(FineStrategy):
    def __init__(self, rate: float = 5.0):
        self._rate = rate

    def calculate(self, overdue_days: int) -> float:
        return max(overdue_days, 0) * self._rate


class CappedFineStrategy(FineStrategy):
    def __init__(self, rate: float = 5.0, cap: float = 200.0):
        self._rate = rate
        self._cap  = cap

    def calculate(self, overdue_days: int) -> float:
        return min(max(overdue_days, 0) * self._rate, self._cap)


class TieredFineStrategy(FineStrategy):
    """Rs.5/day for first 7 days, Rs.10/day after."""
    def calculate(self, overdue_days: int) -> float:
        days = max(overdue_days, 0)
        if days <= 7:
            return days * 5.0
        return 7 * 5.0 + (days - 7) * 10.0


# =============================================================================
# BookCopy
# =============================================================================

class BookCopy:
    def __init__(self, copy_id: str, book: "Book"):
        self._copy_id = copy_id
        self._book    = book
        self._status  = BookStatus.AVAILABLE

    @property
    def copy_id(self) -> str:
        return self._copy_id

    @property
    def book(self) -> "Book":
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

    def mark_reserved(self) -> None:
        self._status = BookStatus.RESERVED

    def __repr__(self):
        return f"Copy({self._copy_id}, {self._status.name})"


# =============================================================================
# Book
# =============================================================================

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

    def matches(self, query: str, field: str) -> bool:
        target = getattr(self, f"_{field}", "").lower()
        return query.lower() in target

    def __repr__(self):
        return (f"Book(\"{self._title}\" by {self._author} | "
                f"ISBN: {self._isbn} | "
                f"{self.available_count()}/{self.total_copies()} available)")


# =============================================================================
# BorrowRecord
# =============================================================================

class BorrowRecord:
    def __init__(self, member: "Member", copy: BookCopy,
                 loan_days: int = 14,
                 fine_strategy: Optional[FineStrategy] = None):
        self._record_id     = str(uuid.uuid4())[:8].upper()
        self._member        = member
        self._copy          = copy
        self._borrow_date   = date.today()
        self._due_date      = self._borrow_date + timedelta(days=loan_days)
        self._return_date:  Optional[date] = None
        self._fine_strategy = fine_strategy or FlatFineStrategy()

    @property
    def record_id(self) -> str:
        return self._record_id

    @property
    def member(self) -> "Member":
        return self._member

    @property
    def copy(self) -> BookCopy:
        return self._copy

    @property
    def borrow_date(self) -> date:
        return self._borrow_date

    @property
    def due_date(self) -> date:
        return self._due_date

    @property
    def return_date(self) -> Optional[date]:
        return self._return_date

    @property
    def is_returned(self) -> bool:
        return self._return_date is not None

    def is_overdue(self) -> bool:
        check = self._return_date or date.today()
        return check > self._due_date

    def overdue_days(self) -> int:
        check = self._return_date or date.today()
        return max((check - self._due_date).days, 0)

    def calculate_fine(self) -> float:
        return self._fine_strategy.calculate(self.overdue_days())

    def mark_returned(self) -> None:
        if self.is_returned:
            raise RuntimeError(f"Record {self._record_id} already marked returned")
        self._return_date = date.today()

    def __repr__(self):
        status = "RETURNED" if self.is_returned else ("OVERDUE" if self.is_overdue() else "ACTIVE")
        return (f"BorrowRecord({self._record_id} | "
                f"'{self._copy.book.title[:20]}' | "
                f"Due: {self._due_date} | {status})")


# =============================================================================
# Member
# =============================================================================

class Member:
    _LIMITS = {
        MemberTier.STUDENT:  3,
        MemberTier.REGULAR:  5,
        MemberTier.PREMIUM: 10,
    }

    def __init__(self, member_id: str, name: str, email: str,
                 tier: MemberTier = MemberTier.REGULAR):
        self._member_id      = member_id
        self._name           = name
        self._email          = email
        self._tier           = tier
        self._status         = MemberStatus.ACTIVE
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
        return self._LIMITS[self._tier]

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

    def outstanding_fines(self) -> float:
        return sum(r.calculate_fine() for r in self._active_borrows if r.is_overdue())

    def __repr__(self):
        return (f"Member({self._member_id} | {self._name} | "
                f"{self._tier.value} | {self._status.name} | "
                f"{len(self._active_borrows)}/{self.borrow_limit} borrowed)")


# =============================================================================
# Observers
# =============================================================================

class LibraryObserver(ABC):
    @abstractmethod
    def on_book_returned(self, book: Book) -> None:
        pass

    @abstractmethod
    def on_overdue(self, record: BorrowRecord) -> None:
        pass


class ConsoleNotifier(LibraryObserver):
    def on_book_returned(self, book: Book) -> None:
        print(f"[NOTIFY] '{book.title}' available again ({book.available_count()} copies)")

    def on_overdue(self, record: BorrowRecord) -> None:
        days = record.overdue_days()
        fine = record.calculate_fine()
        print(f"[NOTIFY] OVERDUE: {record.member.name} | "
              f"'{record.copy.book.title}' | {days} days | Fine: Rs.{fine:.2f}")


# =============================================================================
# Library (Singleton)
# =============================================================================

class Library:
    _instance: Optional["Library"] = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, name: str = "City Library",
                 fine_strategy: Optional[FineStrategy] = None,
                 loan_days: int = 14):
        if hasattr(self, "_initialized"):
            return
        self._name          = name
        self._loan_days     = loan_days
        self._fine_strategy = fine_strategy or FlatFineStrategy()
        self._catalog:      dict[str, Book]         = {}
        self._members:      dict[str, Member]       = {}
        self._records:      dict[str, BorrowRecord] = {}
        self._observers:    list[LibraryObserver]   = [ConsoleNotifier()]
        self._copy_counter  = 0
        self._initialized   = True

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    # ── Book Management ─────────────────────────────────────────────────────
    def add_book(self, book: Book) -> None:
        if book.isbn in self._catalog:
            print(f"[CATALOG] ISBN {book.isbn} already in catalog, skipping")
            return
        self._catalog[book.isbn] = book
        print(f"[CATALOG] Added: {book.title} by {book.author}")

    def add_copies(self, isbn: str, count: int = 1) -> None:
        book = self._get_book(isbn)
        for _ in range(count):
            self._copy_counter += 1
            copy = BookCopy(f"COPY{self._copy_counter:04d}", book)
            book.add_copy(copy)
        print(f"[CATALOG] Added {count} cop{'y' if count == 1 else 'ies'} "
              f"of '{book.title}' ({book.total_copies()} total)")

    # ── Member Management ───────────────────────────────────────────────────
    def register_member(self, member: Member) -> None:
        if member.member_id in self._members:
            print(f"[MEMBER] {member.member_id} already registered")
            return
        self._members[member.member_id] = member
        print(f"[MEMBER] Registered: {member.name} ({member.tier.value})")

    # ── Borrow ─────────────────────────────────────────────────────────────
    def borrow(self, member_id: str, isbn: str) -> BorrowRecord:
        member = self._get_member(member_id)
        book   = self._get_book(isbn)

        if member.status == MemberStatus.SUSPENDED:
            raise RuntimeError(f"Account suspended: {member.name}")
        if not member.can_borrow():
            raise RuntimeError(
                f"{member.name} has reached the {member.borrow_limit}-book limit"
            )
        if member.has_borrowed(isbn):
            raise RuntimeError(f"{member.name} already has '{book.title}'")

        copy = book.first_available()
        if copy is None:
            raise RuntimeError(f"No available copies of '{book.title}'")

        copy.mark_borrowed()
        record = BorrowRecord(member, copy, self._loan_days, self._fine_strategy)
        member.add_record(record)
        self._records[record.record_id] = record

        print(f"[BORROW]  {member.name} → '{book.title}' | "
              f"Due: {record.due_date} | ID: {record.record_id}")
        return record

    # ── Return ─────────────────────────────────────────────────────────────
    def return_book(self, record_id: str) -> float:
        record = self._records.get(record_id)
        if not record:
            raise ValueError(f"Record '{record_id}' not found")
        if record.is_returned:
            raise RuntimeError(f"Record '{record_id}' already closed")

        record.mark_returned()
        record.copy.mark_available()
        record.member.remove_record(record)

        fine = record.calculate_fine()
        book = record.copy.book

        print(f"[RETURN]  '{book.title}' by {record.member.name} | Fine: Rs.{fine:.2f}")

        for obs in self._observers:
            obs.on_book_returned(book)

        return fine

    # ── Search ─────────────────────────────────────────────────────────────
    def search(self, query: str, by: str = "title") -> list[Book]:
        if by not in ("title", "author", "genre", "isbn"):
            raise ValueError(f"Cannot search by '{by}'")
        return [b for b in self._catalog.values() if b.matches(query, by)]

    def available_books(self) -> list[Book]:
        return [b for b in self._catalog.values() if b.available_count() > 0]

    def member_borrows(self, member_id: str) -> list[BorrowRecord]:
        return self._get_member(member_id).active_borrows

    # ── Overdue ────────────────────────────────────────────────────────────
    def check_overdues(self) -> list[BorrowRecord]:
        overdue = [r for r in self._records.values()
                   if not r.is_returned and r.is_overdue()]
        for r in overdue:
            for obs in self._observers:
                obs.on_overdue(r)
        return overdue

    # ── Status ─────────────────────────────────────────────────────────────
    def status(self) -> None:
        active_count = sum(1 for r in self._records.values() if not r.is_returned)
        print(f"\n{'=' * 55}")
        print(f"  {self._name}")
        print(f"{'=' * 55}")
        print(f"  Books in catalog  : {len(self._catalog)}")
        print(f"  Registered members: {len(self._members)}")
        print(f"  Active borrows    : {active_count}")
        print(f"\n  Catalog:")
        for book in self._catalog.values():
            avail = book.available_count()
            total = book.total_copies()
            print(f"    [{avail}/{total}] {book.title} — {book.author}")
        print(f"{'=' * 55}\n")

    # ── Helpers ────────────────────────────────────────────────────────────
    def _get_book(self, isbn: str) -> Book:
        book = self._catalog.get(isbn)
        if not book:
            raise ValueError(f"ISBN '{isbn}' not in catalog")
        return book

    def _get_member(self, member_id: str) -> Member:
        member = self._members.get(member_id)
        if not member:
            raise ValueError(f"Member '{member_id}' not found")
        return member


# =============================================================================
# Demo
# =============================================================================

if __name__ == "__main__":
    print("=" * 55)
    print("  LIBRARY MANAGEMENT SYSTEM DEMO")
    print("=" * 55)

    Library.reset()
    lib = Library("Central City Library", loan_days=14)

    # ── Add books ──────────────────────────────────────────────────────────
    books_data = [
        ("978-0-13-468599-1", "Clean Code",               "Robert C. Martin", "Programming"),
        ("978-0-20-163361-0", "Design Patterns",           "Gang of Four",     "Programming"),
        ("978-0-13-235088-4", "The Pragmatic Programmer",  "Hunt & Thomas",    "Programming"),
        ("978-0-06-112008-4", "To Kill a Mockingbird",     "Harper Lee",       "Fiction"),
    ]

    copies = [3, 2, 1, 2]
    for (isbn, title, author, genre), n in zip(books_data, copies):
        lib.add_book(Book(isbn, title, author, genre))
        lib.add_copies(isbn, n)

    # ── Register members ───────────────────────────────────────────────────
    members = [
        Member("M001", "Alice",   "alice@mail.com",  MemberTier.PREMIUM),
        Member("M002", "Bob",     "bob@mail.com",    MemberTier.REGULAR),
        Member("M003", "Carol",   "carol@mail.com",  MemberTier.STUDENT),
    ]
    for m in members:
        lib.register_member(m)

    lib.status()

    # ── Scenario 1: Normal borrows ─────────────────────────────────────────
    print("--- Scenario 1: Normal borrows ---")
    r1 = lib.borrow("M001", "978-0-13-468599-1")   # Alice: Clean Code
    r2 = lib.borrow("M002", "978-0-13-468599-1")   # Bob: Clean Code (copy 2)
    r3 = lib.borrow("M001", "978-0-20-163361-0")   # Alice: Design Patterns

    # ── Scenario 2: Error cases ────────────────────────────────────────────
    print("\n--- Scenario 2: Error cases ---")
    try:
        lib.borrow("M001", "978-0-13-468599-1")    # Already borrowed by Alice
    except RuntimeError as e:
        print(f"Expected: {e}")

    try:
        lib.borrow("M003", "978-0-13-235088-4")   # Carol: only 1 copy
        lib.borrow("M002", "978-0-13-235088-4")   # Bob: no copies left
    except RuntimeError as e:
        print(f"Expected: {e}")

    # ── Scenario 3: Return with fine simulation ────────────────────────────
    print("\n--- Scenario 3: Returns ---")
    fine1 = lib.return_book(r1.record_id)
    print(f"Alice's fine: Rs.{fine1:.2f}")

    # ── Scenario 4: Search ─────────────────────────────────────────────────
    print("\n--- Scenario 4: Search ---")
    results = lib.search("design", by="title")
    print(f"Search 'design' by title: {[b.title for b in results]}")

    results = lib.search("programming", by="genre")
    print(f"Search 'programming' by genre: {[b.title for b in results]}")

    results = lib.search("harper", by="author")
    print(f"Search 'harper' by author: {[b.title for b in results]}")

    # ── Scenario 5: Member info ────────────────────────────────────────────
    print("\n--- Scenario 5: Member borrows ---")
    for record in lib.member_borrows("M001"):
        print(f"  {record}")

    # ── Scenario 6: Strategy swap ──────────────────────────────────────────
    print("\n--- Scenario 6: Capped fine strategy ---")
    Library.reset()
    lib2 = Library("Test Library", fine_strategy=CappedFineStrategy(rate=5.0, cap=50.0))
    lib2.add_book(Book("999", "Test Book", "Author"))
    lib2.add_copies("999", 1)
    member_x = Member("X001", "Xavier", "x@mail.com")
    lib2.register_member(member_x)
    rx = lib2.borrow("X001", "999")
    # Simulate overdue: artificially set borrow date far back
    from datetime import date, timedelta
    rx._borrow_date = date.today() - timedelta(days=30)
    rx._due_date    = rx._borrow_date + timedelta(days=14)
    print(f"Overdue days: {rx.overdue_days()}")
    print(f"Fine (capped at Rs.50): Rs.{rx.calculate_fine():.2f}")

    lib.status()
    print("\nAll scenarios completed.")
