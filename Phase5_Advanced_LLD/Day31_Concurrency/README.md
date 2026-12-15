# Day 31: Concurrency for Object-Oriented Design

## Welcome to Phase 5

Phases 1–4 taught you to design objects, apply patterns, build complete LLD systems and think about scale. Every design so far quietly assumed **one thing happens at a time**. Real systems don't work like that:

- Two customers click "Book seat A7" in the same millisecond
- Ten threads update the same bank balance
- A cache is read by 500 request handlers at once

Phase 5 (Days 31–35) tackles the LLD problems interviewers ask *after* the classics: concurrency, caches, rate limiters, ticket booking, notification systems and ride sharing. Today lays the foundation: **how to make a class correct when many threads use it at once.**

---

## Learning Objectives

By the end of today you will be able to:
- Explain what a **race condition** is and spot one in code
- Make a class **thread-safe** with `threading.Lock`
- Avoid **deadlocks** with consistent lock ordering
- Coordinate producers and consumers with `threading.Condition` and `queue.Queue`
- Use **optimistic concurrency** (version numbers / compare-and-set) instead of locks

---

## Threads, Processes and the GIL — The 2-Minute Version

| Concept | What it is | Python notes |
|---------|------------|--------------|
| Process | Separate program with its own memory | `multiprocessing` — true parallel CPU work |
| Thread | Separate flow of execution *sharing* memory | `threading` — great for I/O-bound work |
| GIL | Global Interpreter Lock — one thread runs Python bytecode at a time | Does **not** make your code thread-safe! |

The most common misconception: *"Python has a GIL, so I don't need locks."* Wrong. The GIL protects the interpreter's internals, not **your** invariants. A thread can be paused between *any* two bytecode instructions — including in the middle of `self.balance += amount`.

---

## The Race Condition

```python
class Counter:
    def __init__(self):
        self.value = 0

    def increment(self):
        self.value += 1     # looks atomic... it is NOT
```

`self.value += 1` is really three steps:

```
1. read  self.value      (say 41)
2. add   1               (42)
3. write self.value = 42
```

Two threads interleaving:

```
Thread A: read 41
Thread B: read 41
Thread A: write 42
Thread B: write 42      ← one increment is LOST
```

A **race condition** is any bug where the result depends on the timing of threads. They are nasty because they are rare, hard to reproduce and invisible in normal tests.

---

## Fix #1: A Lock (Mutual Exclusion)

```python
import threading

class Counter:
    def __init__(self):
        self._value = 0
        self._lock = threading.Lock()

    def increment(self):
        with self._lock:          # only one thread at a time in here
            self._value += 1

    @property
    def value(self):
        with self._lock:
            return self._value
```

Rules of thumb:
1. **Encapsulation first.** If the data is private, only your methods touch it — so only your methods need locks. Day 4 just paid off.
2. **Lock around the whole invariant**, not single lines. "Check balance, then withdraw" must be ONE critical section.
3. **Keep critical sections small.** Never do I/O (network, disk, `sleep`) while holding a lock.
4. Use `with lock:` — it releases even if an exception is raised.

### Check-then-act must be atomic

```python
# BROKEN: another thread can withdraw between the check and the act
def withdraw(self, amount):
    if self._balance >= amount:          # check
        self._balance -= amount          # act

# CORRECT
def withdraw(self, amount):
    with self._lock:
        if self._balance < amount:
            raise InsufficientFunds()
        self._balance -= amount
```

"Is the seat free? → book it" is the same pattern. That's exactly the double-booking bug from Day 21 when two requests arrive together.

---

## Lock vs RLock

| | `Lock` | `RLock` (re-entrant) |
|--|--------|----------------------|
| Same thread acquires twice | **Deadlocks itself** | Allowed (counts acquisitions) |
| Use when | Methods don't call each other while locked | A locked method calls another locked method |

```python
class Inventory:
    def __init__(self):
        self._lock = threading.RLock()
        self._stock = {}

    def remove(self, sku, n):
        with self._lock:
            if self.available(sku) < n:     # available() also takes the lock — fine with RLock
                raise ValueError("not enough")
            self._stock[sku] -= n

    def available(self, sku):
        with self._lock:
            return self._stock.get(sku, 0)
```

---

## Deadlock

Two threads, two locks, opposite order:

```
Thread 1: transfer(A → B)   locks A ... waits for B
Thread 2: transfer(B → A)   locks B ... waits for A      → both wait forever
```

### Fix: Always acquire locks in a global order

```python
def transfer(src, dst, amount):
    first, second = sorted([src, dst], key=lambda acc: acc.account_id)
    with first.lock:
        with second.lock:
            src.withdraw(amount)
            dst.deposit(amount)
```

If every thread locks accounts in id order, a cycle of waiting is impossible. The four conditions for deadlock (Coffman): mutual exclusion, hold-and-wait, no preemption, circular wait — **lock ordering breaks circular wait.**

Other tools: `lock.acquire(timeout=1)` to give up instead of waiting forever, and keeping lock scopes so small that you never need two at once.

---

## Coordination: Condition Variables

Locks stop threads from colliding. **Conditions** let threads *wait for something to become true*.

```python
import threading
from collections import deque

class BoundedQueue:
    def __init__(self, capacity):
        self._items = deque()
        self._capacity = capacity
        self._cond = threading.Condition()

    def put(self, item):
        with self._cond:
            while len(self._items) >= self._capacity:   # ALWAYS while, never if
                self._cond.wait()                       # releases the lock while waiting
            self._items.append(item)
            self._cond.notify_all()

    def get(self):
        with self._cond:
            while not self._items:
                self._cond.wait()
            item = self._items.popleft()
            self._cond.notify_all()
            return item
```

Why `while` and not `if`? Because when a waiting thread wakes up, another thread may have grabbed the item first ("spurious wakeups" and stolen wakeups). Always re-check the condition.

In production Python, prefer the battle-tested `queue.Queue(maxsize=...)`, which is exactly this.

---

## Higher-Level Tools

```python
from concurrent.futures import ThreadPoolExecutor
import queue

# A pool of worker threads
with ThreadPoolExecutor(max_workers=8) as pool:
    results = list(pool.map(fetch_price, symbols))

# Thread-safe FIFO for producer/consumer pipelines
jobs = queue.Queue(maxsize=100)
jobs.put(job)        # blocks when full  → natural back-pressure
job = jobs.get()     # blocks when empty
jobs.task_done()
```

Prefer these over hand-rolled threads. Fewer locks you write = fewer bugs you own.

---

## Optimistic Concurrency: No Locks, Detect Conflicts

Locks are **pessimistic**: "assume conflict, block everyone". When conflicts are rare (most web traffic), **optimistic** concurrency is faster and works across machines:

1. Read the value **and its version**
2. Compute the new value
3. Write *only if* the version is unchanged (**compare-and-set**); otherwise retry

```python
class VersionedRecord:
    def __init__(self, value):
        self.value, self.version = value, 0

def compare_and_set(record, expected_version, new_value):
    if record.version != expected_version:
        raise ConflictError("someone else updated it first")
    record.value = new_value
    record.version += 1
```

This is how databases do it at scale:

```sql
UPDATE seats SET status = 'HELD', version = version + 1
WHERE seat_id = 'A7' AND version = 3;
-- 0 rows updated?  Someone beat you → retry or tell the user
```

| | Pessimistic (locks) | Optimistic (versions) |
|--|---------------------|------------------------|
| Conflicts | Prevented by blocking | Detected at write time |
| Best when | Conflicts are frequent | Conflicts are rare |
| Works across servers | Needs a distributed lock | Yes — the DB row is the arbiter |
| Failure mode | Deadlock, contention | Retries / user-visible conflicts |

---

## Designing a Thread-Safe Class — Checklist

```
1. Which fields form an invariant together?        → protect them with ONE lock
2. Which methods read-then-write?                   → whole method inside the lock
3. Do locked methods call each other?               → RLock, or private unlocked helpers
4. Will we ever hold two locks?                     → define a global lock order
5. Does anything wait for a state?                  → Condition / queue.Queue
6. Could this run on several SERVERS?               → in-process locks are not enough:
                                                       use DB constraints, versions, or
                                                       a distributed lock (Day 36+)
```

Point 6 is the bridge to HLD: a `threading.Lock` protects one process. Ten app servers need the **database** (unique constraints, `SELECT ... FOR UPDATE`, version columns) or a coordination service.

---

## Key Takeaways

| Concept | One-liner |
|---------|-----------|
| Race condition | Result depends on thread timing; `x += 1` is not atomic |
| Lock | One thread at a time in a critical section — guard the whole invariant |
| RLock | Same thread may re-enter |
| Deadlock | Circular waiting; fix with a global lock order |
| Condition | Wait (in a `while` loop) until a state becomes true |
| `queue.Queue` | Production-ready producer/consumer |
| Optimistic concurrency | Version + compare-and-set; retry on conflict |

---

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| "The GIL makes it safe" | It doesn't protect your invariants — lock them |
| Locking each line separately | Lock the whole check-then-act |
| `if` around `wait()` | Always `while` |
| Holding a lock during I/O | Copy what you need, release, then do I/O |
| Locks in different orders | Sort by a stable id before locking |
| Thinking per-process locks work across servers | Use the database or a distributed lock |

---

## Exercises

Guided practice (locked, one at a time):

```bash
cd Phase5_Advanced_LLD/Day31_Concurrency
python practice.py          # shows / unlocks the current exercise
python practice.py check    # run the checks
python practice.py hint     # one hint at a time
```

1. **Thread-safe bank transfers** — locks + deadlock-free lock ordering
2. **Bounded blocking queue** — producer/consumer with `Condition`
3. **Optimistic concurrency store** — compare-and-set with retries

---

## Next Up
**Day 32: LRU Cache & Rate Limiter (LLD)** — two of the most-asked LLD interview questions, built from scratch with O(1) operations and pluggable algorithms.
