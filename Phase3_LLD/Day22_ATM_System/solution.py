"""
Day 22: ATM System — Complete Solution
======================================
Patterns used: Singleton, State, Command (transactions)
Run this file directly to see the demo.
"""

from __future__ import annotations
import hashlib
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum, auto
from typing import Optional


# =============================================================================
# Enums
# =============================================================================

class TransactionType(Enum):
    WITHDRAW  = "WITHDRAW"
    DEPOSIT   = "DEPOSIT"
    INQUIRY   = "INQUIRY"


class CardStatus(Enum):
    ACTIVE  = auto()
    BLOCKED = auto()
    EXPIRED = auto()


class ATMState(Enum):
    IDLE          = auto()
    CARD_INSERTED = auto()
    AUTHENTICATED = auto()


# =============================================================================
# Transaction (Command / Record)
# =============================================================================

@dataclass
class Transaction:
    txn_type:   TransactionType
    amount:     float
    balance_after: float
    timestamp:  datetime = field(default_factory=datetime.now)

    def __repr__(self):
        ts = self.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        sign = "+" if self.txn_type == TransactionType.DEPOSIT else (
               "-" if self.txn_type == TransactionType.WITHDRAW else " ")
        return (f"[{ts}] {self.txn_type.value:10s} "
                f"{sign}Rs.{self.amount:9.2f}  "
                f"Balance: Rs.{self.balance_after:.2f}")


# =============================================================================
# Card
# =============================================================================

def _hash_pin(pin: str) -> str:
    return hashlib.sha256(pin.encode()).hexdigest()


class Card:
    def __init__(self, card_number: str, pin: str, expiry: date):
        self._card_number = card_number
        self._pin_hash    = _hash_pin(pin)
        self._expiry      = expiry
        self._status      = CardStatus.ACTIVE

    @property
    def card_number(self) -> str:
        return self._card_number

    @property
    def status(self) -> CardStatus:
        return self._status

    def is_usable(self) -> bool:
        if self._status != CardStatus.ACTIVE:
            return False
        if date.today() > self._expiry:
            self._status = CardStatus.EXPIRED
            return False
        return True

    def verify_pin(self, entered_pin: str) -> bool:
        return self._pin_hash == _hash_pin(entered_pin)

    def block(self) -> None:
        self._status = CardStatus.BLOCKED

    def unblock(self) -> None:
        self._status = CardStatus.ACTIVE

    def __repr__(self):
        masked = "*" * 12 + self._card_number[-4:]
        return f"Card({masked}, {self._status.name})"


# =============================================================================
# Account
# =============================================================================

class Account:
    def __init__(self, account_number: str, holder_name: str,
                 balance: float, card: Card):
        self._account_number = account_number
        self._holder_name    = holder_name
        self._balance        = balance
        self._card           = card
        self._transactions:  list[Transaction] = []

    @property
    def account_number(self) -> str:
        return self._account_number

    @property
    def holder_name(self) -> str:
        return self._holder_name

    @property
    def balance(self) -> float:
        return self._balance

    @property
    def card(self) -> Card:
        return self._card

    def debit(self, amount: float) -> None:
        if amount > self._balance:
            raise RuntimeError(
                f"Insufficient balance. Have Rs.{self._balance:.2f}, need Rs.{amount:.2f}"
            )
        self._balance -= amount
        self._transactions.append(
            Transaction(TransactionType.WITHDRAW, amount, self._balance)
        )

    def credit(self, amount: float) -> None:
        self._balance += amount
        self._transactions.append(
            Transaction(TransactionType.DEPOSIT, amount, self._balance)
        )

    def log_inquiry(self) -> None:
        self._transactions.append(
            Transaction(TransactionType.INQUIRY, 0.0, self._balance)
        )

    def mini_statement(self, count: int = 5) -> list[Transaction]:
        return self._transactions[-count:]

    def __repr__(self):
        return (f"Account({self._account_number} | {self._holder_name} | "
                f"Balance: Rs.{self._balance:.2f})")


# =============================================================================
# CashDispenser
# =============================================================================

class CashDispenser:
    def __init__(self, initial_cash: float = 500_000.0):
        self._total = initial_cash

    @property
    def total_cash(self) -> float:
        return self._total

    def dispense(self, amount: float) -> None:
        if amount > self._total:
            raise RuntimeError(
                f"ATM has insufficient cash. Available: Rs.{self._total:.2f}"
            )
        self._total -= amount

    def reload(self, amount: float) -> None:
        self._total += amount
        print(f"[DISPENSER] Reloaded Rs.{amount:.2f}. Total: Rs.{self._total:.2f}")

    def __repr__(self):
        return f"CashDispenser(Rs.{self._total:.2f} available)"


# =============================================================================
# ATM Session
# =============================================================================

class ATMSession:
    DAILY_LIMIT      = 20_000.0
    MAX_PIN_ATTEMPTS = 3

    def __init__(self, card: Card, account: Account):
        self._card              = card
        self._account           = account
        self._authenticated     = False
        self._wrong_pin_count   = 0
        self._daily_withdrawn   = 0.0
        self._session_start     = datetime.now()

    @property
    def card(self) -> Card:
        return self._card

    @property
    def account(self) -> Account:
        return self._account

    @property
    def is_authenticated(self) -> bool:
        return self._authenticated

    @property
    def wrong_pin_count(self) -> int:
        return self._wrong_pin_count

    def authenticate(self, pin: str) -> bool:
        if self._card.verify_pin(pin):
            self._authenticated = True
            self._wrong_pin_count = 0
            return True
        self._wrong_pin_count += 1
        remaining = self.MAX_PIN_ATTEMPTS - self._wrong_pin_count
        if self._wrong_pin_count >= self.MAX_PIN_ATTEMPTS:
            self._card.block()
            print(f"[SECURITY] Card {self._card.card_number[-4:]} BLOCKED after "
                  f"{self.MAX_PIN_ATTEMPTS} failed attempts")
        else:
            print(f"[AUTH]     Wrong PIN. {remaining} attempt(s) remaining")
        return False

    def can_withdraw(self, amount: float) -> bool:
        return (self._daily_withdrawn + amount) <= self.DAILY_LIMIT

    def record_withdrawal(self, amount: float) -> None:
        self._daily_withdrawn += amount

    def remaining_daily_limit(self) -> float:
        return self.DAILY_LIMIT - self._daily_withdrawn


# =============================================================================
# ATM (Singleton + State Machine)
# =============================================================================

class ATM:
    _instance: Optional["ATM"] = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, atm_id: str = "ATM-001",
                 initial_cash: float = 500_000.0):
        if hasattr(self, "_initialized"):
            return
        self._atm_id    = atm_id
        self._dispenser = CashDispenser(initial_cash)
        self._state     = ATMState.IDLE
        self._session:  Optional[ATMSession] = None
        self._accounts: dict[str, Account]   = {}   # card_number → Account
        self._initialized = True

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    # ── Admin ───────────────────────────────────────────────────────────────
    def register_account(self, account: Account) -> None:
        self._accounts[account.card.card_number] = account

    def reload_cash(self, amount: float) -> None:
        self._dispenser.reload(amount)

    # ── State: IDLE → CARD_INSERTED ────────────────────────────────────────
    def insert_card(self, card_number: str) -> Optional[ATMSession]:
        if self._state != ATMState.IDLE:
            print("[ATM] Please eject the current card first")
            return None

        account = self._accounts.get(card_number)
        if not account:
            print(f"[ATM] Card not recognised")
            return None

        card = account.card
        if not card.is_usable():
            print(f"[ATM] Card is {card.status.name}. Cannot proceed.")
            return None

        self._session = ATMSession(card, account)
        self._state   = ATMState.CARD_INSERTED
        print(f"[ATM] Card inserted. Please enter your PIN.")
        return self._session

    # ── State: CARD_INSERTED → AUTHENTICATED ──────────────────────────────
    def authenticate(self, session: ATMSession, pin: str) -> bool:
        self._require_state(ATMState.CARD_INSERTED)
        success = session.authenticate(pin)
        if success:
            self._state = ATMState.AUTHENTICATED
            print(f"[ATM] Welcome, {session.account.holder_name}!")
        elif session.card.status == CardStatus.BLOCKED:
            self.eject_card()
        return success

    # ── Authenticated operations ───────────────────────────────────────────
    def check_balance(self, session: ATMSession) -> float:
        self._require_state(ATMState.AUTHENTICATED)
        self._validate_session(session)
        balance = session.account.balance
        session.account.log_inquiry()
        print(f"[BALANCE]  Rs.{balance:.2f}")
        return balance

    def withdraw(self, session: ATMSession, amount: float) -> bool:
        self._require_state(ATMState.AUTHENTICATED)
        self._validate_session(session)

        if amount <= 0:
            print("[WITHDRAW] Amount must be positive")
            return False
        if amount % 100 != 0:
            print("[WITHDRAW] Amount must be a multiple of Rs.100")
            return False
        if not session.can_withdraw(amount):
            remaining = session.remaining_daily_limit()
            print(f"[WITHDRAW] Daily limit exceeded. "
                  f"Remaining today: Rs.{remaining:.2f}")
            return False
        if amount > session.account.balance:
            print(f"[WITHDRAW] Insufficient balance "
                  f"(have Rs.{session.account.balance:.2f})")
            return False
        try:
            self._dispenser.dispense(amount)
        except RuntimeError as e:
            print(f"[WITHDRAW] {e}")
            return False

        session.account.debit(amount)
        session.record_withdrawal(amount)
        print(f"[WITHDRAW] Rs.{amount:.2f} dispensed. "
              f"Balance: Rs.{session.account.balance:.2f}")
        return True

    def deposit(self, session: ATMSession, amount: float) -> None:
        self._require_state(ATMState.AUTHENTICATED)
        self._validate_session(session)
        if amount <= 0:
            print("[DEPOSIT] Amount must be positive")
            return
        session.account.credit(amount)
        self._dispenser._total += amount   # cash is now in the ATM
        print(f"[DEPOSIT]  Rs.{amount:.2f} deposited. "
              f"Balance: Rs.{session.account.balance:.2f}")

    def mini_statement(self, session: ATMSession, count: int = 5) -> None:
        self._require_state(ATMState.AUTHENTICATED)
        self._validate_session(session)
        txns = session.account.mini_statement(count)
        print(f"\n  Mini Statement — {session.account.holder_name}")
        print(f"  {'─' * 60}")
        if not txns:
            print("  No transactions found.")
        for txn in txns:
            print(f"  {txn}")
        print(f"  {'─' * 60}\n")

    # ── Eject / End session ────────────────────────────────────────────────
    def eject_card(self) -> None:
        if self._session:
            print(f"[ATM] Card ejected. Goodbye, "
                  f"{self._session.account.holder_name if self._session.is_authenticated else 'user'}!")
        self._session = None
        self._state   = ATMState.IDLE

    # ── Status ─────────────────────────────────────────────────────────────
    def status(self) -> None:
        print(f"\n  ATM ID : {self._atm_id}")
        print(f"  State  : {self._state.name}")
        print(f"  Cash   : {self._dispenser}")
        print(f"  Accounts registered: {len(self._accounts)}\n")

    # ── Guards ─────────────────────────────────────────────────────────────
    def _require_state(self, required: ATMState) -> None:
        if self._state != required:
            raise RuntimeError(
                f"Operation not allowed in state {self._state.name}. "
                f"Required: {required.name}"
            )

    def _validate_session(self, session: ATMSession) -> None:
        if session is not self._session:
            raise RuntimeError("Invalid session")
        if not session.is_authenticated:
            raise RuntimeError("Session not authenticated")


# =============================================================================
# Demo
# =============================================================================

if __name__ == "__main__":
    print("=" * 55)
    print("  ATM SYSTEM DEMO")
    print("=" * 55)

    ATM.reset()
    atm = ATM("ATM-MUM-001", initial_cash=100_000.0)

    # ── Setup accounts ──────────────────────────────────────────────────────
    from datetime import date
    card1 = Card("4111111111111111", "1234", date(2027, 12, 31))
    card2 = Card("4222222222222222", "5678", date(2027, 6, 30))
    card3 = Card("4333333333333333", "9999", date(2027, 1, 1))

    acc1 = Account("ACC001", "Alice Sharma", 50_000.0, card1)
    acc2 = Account("ACC002", "Bob Patel",    10_000.0, card2)
    acc3 = Account("ACC003", "Carol Singh",   5_000.0, card3)

    atm.register_account(acc1)
    atm.register_account(acc2)
    atm.register_account(acc3)

    atm.status()

    # ── Scenario 1: Correct PIN + operations ──────────────────────────────
    print("--- Scenario 1: Normal session ---")
    session = atm.insert_card("4111111111111111")
    atm.authenticate(session, "1234")

    atm.check_balance(session)
    atm.withdraw(session, 5_000.0)
    atm.withdraw(session, 3_000.0)
    atm.deposit(session, 2_000.0)
    atm.mini_statement(session, 5)
    atm.eject_card()

    # ── Scenario 2: Wrong PIN × 3 → Card blocked ──────────────────────────
    print("\n--- Scenario 2: 3 wrong PINs ---")
    session2 = atm.insert_card("4222222222222222")
    atm.authenticate(session2, "0000")
    atm.authenticate(session2, "1111")
    atm.authenticate(session2, "2222")   # 3rd → card blocked, auto-eject

    print(f"Bob's card status: {card2.status.name}")

    # ── Try using blocked card ──────────────────────────────────────────────
    print("\n--- Trying blocked card ---")
    atm.insert_card("4222222222222222")   # should decline

    # ── Scenario 3: Daily limit ────────────────────────────────────────────
    print("\n--- Scenario 3: Daily limit check ---")
    session3 = atm.insert_card("4111111111111111")
    atm.authenticate(session3, "1234")
    # Rs.5000 + Rs.3000 already withdrawn = Rs.8000 of Rs.20000 used
    atm.withdraw(session3, 15_000.0)   # Rs.8000 + Rs.15000 > Rs.20000 limit
    atm.withdraw(session3, 12_000.0)   # within limit: Rs.8000 + Rs.12000 = Rs.20000 exactly
    atm.withdraw(session3, 100.0)      # limit exceeded now
    atm.eject_card()

    # ── Scenario 4: Insufficient balance ──────────────────────────────────
    print("\n--- Scenario 4: Insufficient balance ---")
    session4 = atm.insert_card("4333333333333333")
    atm.authenticate(session4, "9999")
    atm.check_balance(session4)
    atm.withdraw(session4, 10_000.0)   # only Rs.5000 in account
    atm.eject_card()

    print("\nAll scenarios completed.")
