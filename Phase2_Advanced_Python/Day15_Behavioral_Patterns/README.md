# Day 15: Behavioral Patterns

## Learning Objectives
By end of today you will:
- Implement Observer, Strategy, and Command patterns
- Know when each applies in system design
- See how behavioral patterns make code loosely coupled

---

## 1. Observer Pattern

**Intent:** Define a one-to-many dependency. When one object (Subject) changes state, all its observers are notified automatically.

**When:** Event systems, pub-sub, real-time updates, model-view separation.

```python
from abc import ABC, abstractmethod


class Observer(ABC):
    @abstractmethod
    def update(self, event, data): pass


class Subject:
    def __init__(self):
        self._observers: dict[str, list[Observer]] = {}

    def subscribe(self, event, observer: Observer):
        self._observers.setdefault(event, []).append(observer)

    def unsubscribe(self, event, observer: Observer):
        if event in self._observers:
            self._observers[event].remove(observer)

    def notify(self, event, data=None):
        for obs in self._observers.get(event, []):
            obs.update(event, data)


class StockMarket(Subject):
    def __init__(self):
        super().__init__()
        self._prices = {}

    def update_price(self, ticker, price):
        old_price = self._prices.get(ticker, price)
        self._prices[ticker] = price
        self.notify("price_change", {
            "ticker": ticker,
            "old": old_price,
            "new": price,
            "change": price - old_price,
        })


class PriceAlertObserver(Observer):
    def __init__(self, name, threshold):
        self.name      = name
        self.threshold = threshold

    def update(self, event, data):
        change_pct = abs(data["change"]) / data["old"] * 100
        if change_pct >= self.threshold:
            direction = "UP" if data["change"] > 0 else "DOWN"
            print(f"ALERT [{self.name}]: {data['ticker']} went {direction} "
                  f"by {change_pct:.1f}% to ${data['new']:.2f}")


class LoggingObserver(Observer):
    def update(self, event, data):
        print(f"[LOG] {data['ticker']}: ${data['old']:.2f} → ${data['new']:.2f}")


class PortfolioObserver(Observer):
    def __init__(self, portfolio: dict):
        self.portfolio = portfolio

    def update(self, event, data):
        ticker = data["ticker"]
        if ticker in self.portfolio:
            shares = self.portfolio[ticker]
            value_change = data["change"] * shares
            print(f"[PORTFOLIO] {ticker} holding changed by ${value_change:.2f} "
                  f"({shares} shares)")


market = StockMarket()

alert  = PriceAlertObserver("BigMover Alert", threshold=2.0)
logger = LoggingObserver()
portf  = PortfolioObserver({"AAPL": 100, "GOOGL": 50})

market.subscribe("price_change", alert)
market.subscribe("price_change", logger)
market.subscribe("price_change", portf)

market.update_price("AAPL",  150.00)
market.update_price("AAPL",  155.00)   # 3.3% — triggers alert
market.update_price("GOOGL", 2800.00)
market.update_price("GOOGL", 2750.00)  # -1.8% — no alert
```

---

## 2. Strategy Pattern

**Intent:** Define a family of algorithms, encapsulate each one, and make them interchangeable.

**When:** You need to choose an algorithm at runtime. Sorting, payment methods, routing, pricing, compression.

```python
from abc import ABC, abstractmethod


class SortStrategy(ABC):
    @abstractmethod
    def sort(self, data: list) -> list: pass

    def name(self) -> str:
        return type(self).__name__


class BubbleSort(SortStrategy):
    def sort(self, data):
        arr = data[:]
        n = len(arr)
        for i in range(n):
            for j in range(n - i - 1):
                if arr[j] > arr[j + 1]:
                    arr[j], arr[j + 1] = arr[j + 1], arr[j]
        return arr


class QuickSort(SortStrategy):
    def sort(self, data):
        if len(data) <= 1:
            return data
        pivot = data[len(data) // 2]
        left  = [x for x in data if x < pivot]
        mid   = [x for x in data if x == pivot]
        right = [x for x in data if x > pivot]
        return self.sort(left) + mid + self.sort(right)


class MergeSort(SortStrategy):
    def sort(self, data):
        if len(data) <= 1:
            return data
        mid   = len(data) // 2
        left  = self.sort(data[:mid])
        right = self.sort(data[mid:])
        return self._merge(left, right)

    def _merge(self, left, right):
        result = []
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                result.append(left[i]); i += 1
            else:
                result.append(right[j]); j += 1
        return result + left[i:] + right[j:]


class Sorter:
    def __init__(self, strategy: SortStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: SortStrategy):
        self._strategy = strategy

    def sort(self, data: list) -> list:
        print(f"Sorting with {self._strategy.name()}...")
        return self._strategy.sort(data)


data = [64, 25, 12, 22, 11]
sorter = Sorter(BubbleSort())
print(sorter.sort(data))

sorter.set_strategy(QuickSort())    # swap strategy at runtime
print(sorter.sort(data))

sorter.set_strategy(MergeSort())
print(sorter.sort(data))
```

### Strategy in a Real Payment System

```python
class PaymentStrategy(ABC):
    @abstractmethod
    def pay(self, amount: float) -> bool: pass

class CreditCardPayment(PaymentStrategy):
    def __init__(self, card_number, cvv):
        self._card = f"****{card_number[-4:]}"
        self._cvv  = cvv

    def pay(self, amount):
        print(f"Charging ${amount:.2f} to card {self._card}")
        return True

class PayPalPayment(PaymentStrategy):
    def __init__(self, email):
        self._email = email

    def pay(self, amount):
        print(f"PayPal: sending ${amount:.2f} via {self._email}")
        return True

class CryptoPayment(PaymentStrategy):
    def __init__(self, wallet):
        self._wallet = wallet

    def pay(self, amount):
        print(f"Crypto: sending ${amount:.2f} to {self._wallet[:10]}...")
        return True


class ShoppingCart:
    def __init__(self):
        self._items    = []
        self._strategy = None

    def add_item(self, name, price):
        self._items.append((name, price))

    def set_payment(self, strategy: PaymentStrategy):
        self._strategy = strategy

    def checkout(self):
        total = sum(p for _, p in self._items)
        print(f"\nCheckout: ${total:.2f}")
        if self._strategy:
            self._strategy.pay(total)
        else:
            print("No payment method set!")


cart = ShoppingCart()
cart.add_item("Laptop", 999)
cart.add_item("Mouse", 29)

cart.set_payment(CreditCardPayment("1234567890123456", "123"))
cart.checkout()

cart.set_payment(PayPalPayment("alice@email.com"))
cart.checkout()
```

---

## 3. Command Pattern

**Intent:** Encapsulate a request as an object. This allows: queuing, undo/redo, logging operations.

**When:** You need undo/redo, operation history, macro recording, queuing.

```python
from abc import ABC, abstractmethod


class Command(ABC):
    @abstractmethod
    def execute(self): pass

    @abstractmethod
    def undo(self): pass


class TextEditor:
    def __init__(self):
        self.text = ""

    def insert(self, pos, text):
        self.text = self.text[:pos] + text + self.text[pos:]

    def delete(self, pos, length):
        self.text = self.text[:pos] + self.text[pos + length:]

    def show(self):
        print(f"Text: '{self.text}'")


class InsertCommand(Command):
    def __init__(self, editor: TextEditor, pos, text):
        self._editor = editor
        self._pos    = pos
        self._text   = text

    def execute(self):
        self._editor.insert(self._pos, self._text)

    def undo(self):
        self._editor.delete(self._pos, len(self._text))


class DeleteCommand(Command):
    def __init__(self, editor: TextEditor, pos, length):
        self._editor   = editor
        self._pos      = pos
        self._length   = length
        self._deleted  = ""

    def execute(self):
        self._deleted = self._editor.text[self._pos:self._pos + self._length]
        self._editor.delete(self._pos, self._length)

    def undo(self):
        self._editor.insert(self._pos, self._deleted)


class CommandHistory:
    def __init__(self):
        self._history = []

    def execute(self, command: Command):
        command.execute()
        self._history.append(command)

    def undo(self):
        if self._history:
            command = self._history.pop()
            command.undo()
        else:
            print("Nothing to undo")


editor  = TextEditor()
history = CommandHistory()

history.execute(InsertCommand(editor, 0, "Hello"))
editor.show()   # Hello

history.execute(InsertCommand(editor, 5, " World"))
editor.show()   # Hello World

history.execute(DeleteCommand(editor, 5, 6))
editor.show()   # Hello

history.undo()
editor.show()   # Hello World

history.undo()
editor.show()   # Hello

history.undo()
editor.show()   # (empty)
```

---

## Pattern Comparison

| Pattern | Core Idea | Key Benefit |
|---------|-----------|-------------|
| Observer | One → Many notification | Loose coupling; add observers without changing subject |
| Strategy | Swap algorithms at runtime | Same interface, different implementations |
| Command | Encapsulate requests as objects | Undo/redo, queuing, history |

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase2_Advanced_Python/Day15_Behavioral_Patterns
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 16: Custom Data Structures** — Implement Linked List, Stack, and Queue from scratch in Python. These are the backbone of many system design solutions.
