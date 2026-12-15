# Day 22: ATM System — LLD

## Problem Statement

Design an ATM System that supports:
- Card insertion and PIN authentication
- Balance inquiry
- Cash withdrawal (with daily limit)
- Cash deposit
- Mini statement (last N transactions)
- Card blocking after 3 wrong PINs

---

## Step 1 — Requirements Breakdown

**Functional Requirements:**
- Authenticate user with card + PIN (3 attempts allowed)
- Check account balance
- Withdraw cash (subject to: balance, daily limit, ATM cash available)
- Deposit cash
- View last 5 transactions
- Block card after 3 failed PIN attempts

**Constraints:**
- Daily withdrawal limit: Rs.20,000
- ATM holds a finite amount of cash
- Blocked cards cannot be used until admin unblocks

---

## Step 2 — Entities → Classes

| Noun | Class or Attribute? |
|------|-------------------|
| ATM | ✓ Class (Singleton) |
| ATMSession | ✓ Class (per card session) |
| Card | ✓ Class |
| Account | ✓ Class |
| Transaction | ✓ Class (dataclass) |
| TransactionType | Enum (WITHDRAW, DEPOSIT, INQUIRY) |
| CardStatus | Enum (ACTIVE, BLOCKED, EXPIRED) |
| ATMState | Enum (IDLE, CARD_INSERTED, AUTHENTICATED) |
| CashDispenser | ✓ Class |

---

## Step 3 — Relationships

```
ATM (Singleton)
  ├── CashDispenser (has-a)
  ├── active_session: ATMSession | None
  └── accounts: dict[card_number → Account]

ATMSession
  ├── references → Card
  ├── references → Account
  ├── wrong_pin_count: int
  └── daily_withdrawn: float

Account
  ├── balance: float
  ├── transactions: list[Transaction]
  └── references → Card (one-to-one)

Card
  ├── card_number: str
  ├── pin_hash: str
  └── status: CardStatus

CashDispenser
  └── total_cash: float
```

---

## Step 4 — Core Methods

```
ATM:
  insert_card(card_number)      → ATMSession
  authenticate(session, pin)    → bool
  check_balance(session)        → float
  withdraw(session, amount)     → bool
  deposit(session, amount)      → None
  mini_statement(session)       → list[Transaction]
  eject_card(session)           → None

ATMSession:
  is_authenticated              → bool (property)
  can_withdraw(amount)          → bool
  record_withdrawal(amount)     → None

CashDispenser:
  dispense(amount)              → None (raises if insufficient)
  reload(amount)                → None
```

---

## Step 5 — Design Patterns Used

| Pattern | Where | Why |
|---------|-------|-----|
| **Singleton** | ATM | One physical ATM machine |
| **State** | ATMState | IDLE → CARD_INSERTED → AUTHENTICATED → IDLE |
| **Command** | Transaction | Each operation is a logged command |
| **Template Method** | ATMOperation | authenticate → validate → execute → log |

---

## Complete Implementation

See `solution.py` for the full runnable code.

### State Machine Flow

```
                   insert_card()
IDLE ─────────────────────────────► CARD_INSERTED
                                         │
                                   authenticate(pin)
                                         │
                              correct ───┼─── wrong (3x → BLOCK CARD → IDLE)
                                         ▼
                                   AUTHENTICATED
                              (balance/withdraw/deposit)
                                         │
                                   eject_card()
                                         ▼
                                        IDLE
```

### PIN Hashing (Security)

```python
import hashlib

def _hash_pin(pin: str) -> str:
    return hashlib.sha256(pin.encode()).hexdigest()

def verify_pin(stored_hash: str, entered_pin: str) -> bool:
    return stored_hash == _hash_pin(entered_pin)
```

### Daily Limit Tracking

```python
class ATMSession:
    def __init__(self, card, account):
        self._daily_withdrawn = 0.0
        self._daily_limit     = 20_000.0
    
    def can_withdraw(self, amount: float) -> bool:
        return (self._daily_withdrawn + amount) <= self._daily_limit
```

---

## Test Scenarios

| Scenario | Expected |
|----------|----------|
| Correct PIN | Session authenticated |
| Wrong PIN × 3 | Card blocked, session ended |
| Withdraw within balance + limit | Success, balance deducted |
| Withdraw > balance | Declined |
| Withdraw > daily limit | Declined |
| Withdraw > ATM cash | Declined |
| Deposit | Balance increased |
| Mini statement | Last 5 transactions shown |
| Use blocked card | Declined immediately |

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase3_LLD/Day22_ATM_System
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up

**Day 23: Chess Game** — Board setup, piece movement rules, check/checkmate detection, and turn management.
