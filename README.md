# Python to System Design: Complete Bootcamp

A structured, hands-on bootcamp taking you from Python OOP basics to full system design proficiency.  
**No rush. No skipping. Consistency wins.**

---

## Who This Is For

- You know Python basics: variables, loops, conditionals, functions
- You want to master OOP (classes, inheritance, design patterns)
- Your end goal is to design real systems confidently (LLD + HLD)

---

## Full Curriculum

### Phase 1: Python OOP Fundamentals (Days 1–10)
Master the building blocks of object-oriented programming.

| Day | Topic | Key Concept |
|-----|-------|-------------|
| 1 | Classes & Objects | Blueprint → Instance |
| 2 | Constructors & Variables | `__init__`, instance vs class vars |
| 3 | Instance, Class & Static Methods | 3 types of methods + when to use each |
| 4 | Encapsulation | Private/protected, data hiding |
| 5 | Inheritance | `super()`, method overriding |
| 6 | Multiple Inheritance & MRO | Diamond problem, method resolution |
| 7 | Polymorphism & Duck Typing | Same interface, different behavior |
| 8 | Abstract Classes & Interfaces | `ABC`, `@abstractmethod` |
| 9 | Magic / Dunder Methods | `__str__`, `__eq__`, `__add__`, etc. |
| 10 | Properties, Getters & Setters | `@property`, controlled access |

### Phase 2: Advanced Python for System Design (Days 11–17)
Bridge the gap between OOP and real-world patterns.

| Day | Topic | Key Concept |
|-----|-------|-------------|
| 11 | Composition vs Inheritance | "has-a" vs "is-a" |
| 12 | SOLID Principles | The 5 rules of good OOP design |
| 13 | Creational Patterns | Singleton, Factory, Builder |
| 14 | Structural Patterns | Adapter, Decorator, Facade |
| 15 | Behavioral Patterns | Observer, Strategy, Command |
| 16 | Custom Data Structures | Linked List, Stack, Queue from scratch |
| 17 | Trees & Graphs | BST, BFS, DFS |

### Phase 3: Low Level Design (Days 18–25)
Design real systems from scratch using everything you've learned.

| Day | Topic | System |
|-----|-------|--------|
| 18 | LLD Approach & Methodology | How to approach any LLD problem |
| 19 | Parking Lot System | Classes, enums, state management |
| 20 | Library Management System | Relationships, search, reservations |
| 21 | Hotel Booking System | Rooms, bookings, availability |
| 22 | ATM System | State machine, transactions |
| 23 | Chess Game | Board, pieces, rules |
| 24 | Elevator System | Scheduling, state, multiple elevators |
| 25 | LLD Review & Interview Prep | Patterns across all systems |

### Phase 4: High Level Design Intro (Days 26–30)
Understand distributed systems and scalability.

| Day | Topic | Key Concept |
|-----|-------|-------------|
| 26 | Scalability Basics | Vertical vs horizontal, bottlenecks |
| 27 | Databases: SQL vs NoSQL | When to use which |
| 28 | Caching & Load Balancing | Redis, CDN, strategies |
| 29 | Message Queues & APIs | REST, async messaging |
| 30 | End-to-End: URL Shortener | Full HLD walkthrough |

### Phase 5: Advanced LLD (Days 31–35)
Concurrency-aware designs: the problems interviewers ask once you know the basics.

| Day | Topic | Key Concept |
|-----|-------|-------------|
| 31 | Concurrency for OOP Design | Locks, lock ordering, Condition, optimistic concurrency |
| 32 | LRU/LFU Cache & Rate Limiter | O(1) data-structure design, pluggable algorithms |
| 33 | Movie Ticket Booking | Seat holds with TTL, all-or-nothing, no double booking |
| 34 | Notification System | Channels, preference routing, retries + DLQ |
| 35 | Ride Sharing | Trip state machine, matching strategies, surge pricing |

### Phase 6: HLD Deep Dives (Days 36–40)
Build the distributed-systems mechanisms yourself, in Python.

| Day | Topic | Key Concept |
|-----|-------|-------------|
| 36 | Consistent Hashing & Replication | Hash ring, vnodes, leader-follower, quorums |
| 37 | Distributed Transactions | 2PC, sagas, transactional outbox |
| 38 | News Feed | Fan-out on write/read, heap merge, celebrity problem |
| 39 | Chat System | Sequencing, presence, offline sync with cursors |
| 40 | Payment System (Capstone) | Double-entry ledger, idempotent PSP calls, reconciliation |

---

## How to Use This Bootcamp

```
For each day:
  1. Open  Phase*/DayXX_Topic/README.md
  2. Read everything — run every code example yourself
  3. Run   python practice.py   inside the day folder (guided practice, below)
  4. Solve the unlocked exercise, use hints only when stuck, run the checks
  5. Compare with the unlocked reference solution, then move on to the next exercise
  6. Only move to the next day when you feel solid
```

---

## 🔒 Guided Practice: One Exercise at a Time

Every day folder (Days 1–40) has **3 locked exercises** that build on each other:
a warm-up, a core problem, and a stretch problem. Only **one exercise is unlocked
at a time**. You unlock the next one by making all of the current one's checks pass.

Each exercise file contains:
- **CONCEPT**: the single idea the exercise trains
- **STORY & TASK**: a realistic scenario and the exact spec
- **THINK BEFORE YOU CODE**: design questions to answer before typing
- a **starter** with the class skeletons and a runnable demo

Hints are revealed **one at a time**, from a gentle nudge to almost the answer. When
you pass, the reference solution is unlocked together with a **KEY INSIGHT**: the
design lesson to take away.

### Commands

From a day folder (for example `cd Phase1_OOP_Fundamentals/Day01_Classes_Objects`):

```bash
python practice.py           # show status / unlock the current exercise
python practice.py check     # run the checks on your solution
python practice.py hint      # reveal the next hint (3 per exercise)
python practice.py reset     # start the day over (your files are backed up)
```

From the repository root:

```bash
python practice.py           # dashboard for all 40 days
python practice.py next      # jump to your next unfinished exercise
python practice.py start 7   # open Day 7
python practice.py check 7   # check Day 7's current exercise
python practice.py hint 7    # next hint for Day 7
```

- Your work goes in `DayXX_*/practice/exNN_*.py`; unlocked solutions go to `practice/solutions/`
- Progress is saved in `.practice_progress.json` at the repository root
- Exercises are stored in an encoded `practice/exercises.vault`. This is an **honor-system
  lock**, not encryption: the point is to keep you from peeking by accident, not to stop you
- Checks run in a separate process with a timeout, so an infinite loop or deadlock just
  fails the check
- No dependencies: standard library only, Python 3.8+

### Suggested Daily Schedule
| Block | Time | Activity |
|-------|------|----------|
| Reading | 30–45 min | Read README, run examples in your editor |
| Practice | 45–60 min | Solve exercises independently |
| Review | 15 min | Reflect, take notes, look up anything unclear |

---

## Folder Structure

```
System_Design_Python/
├── README.md                          ← You are here
├── practice.py                        ← Guided practice engine (dashboard, checks, hints)
│
├── Phase1_OOP_Fundamentals/
│   ├── Day01_Classes_Objects/
│   │   ├── README.md                  ← Full concept explanation
│   │   ├── exercises.py               ← Classic practice problems (Phases 1–2)
│   │   ├── practice.py                ← Guided practice launcher for this day
│   │   └── practice/                  ← Locked exercises, your work, unlocked solutions
│   ├── Day02_Constructors_Variables/
│   ├── Day03_Methods/
│   ├── Day04_Encapsulation/
│   ├── Day05_Inheritance/
│   ├── Day06_Multiple_Inheritance/
│   ├── Day07_Polymorphism/
│   ├── Day08_Abstract_Classes/
│   ├── Day09_Magic_Methods/
│   └── Day10_Properties/
│
├── Phase2_Advanced_Python/
│   ├── Day11_Composition_vs_Inheritance/
│   ├── Day12_SOLID_Principles/
│   ├── Day13_Creational_Patterns/
│   ├── Day14_Structural_Patterns/
│   ├── Day15_Behavioral_Patterns/
│   ├── Day16_Data_Structures/
│   └── Day17_Trees_Graphs/
│
├── Phase3_LLD/
│   ├── Day18_LLD_Approach/
│   ├── Day19_Parking_Lot/
│   ├── Day20_Library_Management/
│   ├── Day21_Hotel_Booking/
│   ├── Day22_ATM_System/
│   ├── Day23_Chess_Game/
│   ├── Day24_Elevator_System/
│   └── Day25_LLD_Review/
│
├── Phase4_HLD_Intro/
│   ├── Day26_Scalability_Basics/
│   ├── Day27_Databases/
│   ├── Day28_Caching_LoadBalancing/
│   ├── Day29_MessageQueues_APIs/
│   └── Day30_URL_Shortener/
│
├── Phase5_Advanced_LLD/
│   ├── Day31_Concurrency/
│   ├── Day32_LRU_Cache_Rate_Limiter/
│   ├── Day33_Movie_Ticket_Booking/
│   ├── Day34_Notification_System/
│   └── Day35_Ride_Sharing/
│
└── Phase6_HLD_Deep_Dives/
    ├── Day36_Consistent_Hashing_Replication/
    ├── Day37_Distributed_Transactions/
    ├── Day38_News_Feed/
    ├── Day39_Chat_System/
    └── Day40_Payment_System/
```

---

## Tools Required

- **Python 3.8+** — check with `python --version`
- **VS Code** (recommended) — install the Python extension
- **Terminal** — to run your `.py` files

---

## Before You Begin — Mindset

**The biggest reason people fail at learning system design is impatience.** They skip Phase 1 because "I already know classes" and jump straight to LLD, only to discover they don't understand why Composition beats Inheritance or when to apply the Strategy pattern. Don't do that.

Every phase builds on the previous. The concepts in Day 12 (SOLID) make Day 19 (Parking Lot) obvious. The data structures in Day 16 make Day 22 (ATM) trivial to reason about. Trust the progression.

Three rules:
1. **Type every example yourself** — reading is not learning. Your fingers need to build muscle memory.
2. **Attempt every exercise before looking at solutions** — struggling for 20 minutes is worth more than reading a solution instantly.
3. **One day at a time** — if you're not solid on Day 5, Day 6 will hurt. There is no shortcut.

---

## Progress Tracker

Track your progress by checking off each day. Honest checkmarks only — put a checkmark only when you solved the exercises yourself, not just read them.

### Phase 1: OOP Fundamentals
- [ ] Day 1 — Classes & Objects
- [ ] Day 2 — Constructors & Variables
- [ ] Day 3 — Methods
- [ ] Day 4 — Encapsulation
- [ ] Day 5 — Inheritance
- [ ] Day 6 — Multiple Inheritance & MRO
- [ ] Day 7 — Polymorphism & Duck Typing
- [ ] Day 8 — Abstract Classes
- [ ] Day 9 — Magic Methods
- [ ] Day 10 — Properties

### Phase 2: Advanced Python
- [ ] Day 11 — Composition vs Inheritance
- [ ] Day 12 — SOLID Principles
- [ ] Day 13 — Creational Patterns
- [ ] Day 14 — Structural Patterns
- [ ] Day 15 — Behavioral Patterns
- [ ] Day 16 — Custom Data Structures
- [ ] Day 17 — Trees & Graphs

### Phase 3: Low Level Design
- [ ] Day 18 — LLD Approach
- [ ] Day 19 — Parking Lot
- [ ] Day 20 — Library Management
- [ ] Day 21 — Hotel Booking
- [ ] Day 22 — ATM System
- [ ] Day 23 — Chess Game
- [ ] Day 24 — Elevator System
- [ ] Day 25 — LLD Review

### Phase 4: High Level Design
- [ ] Day 26 — Scalability Basics
- [ ] Day 27 — Databases
- [ ] Day 28 — Caching & Load Balancing
- [ ] Day 29 — Message Queues & APIs
- [ ] Day 30 — URL Shortener (End-to-End)

### Phase 5: Advanced LLD
- [ ] Day 31 — Concurrency for OOP Design
- [ ] Day 32 — LRU/LFU Cache & Rate Limiter
- [ ] Day 33 — Movie Ticket Booking
- [ ] Day 34 — Notification System
- [ ] Day 35 — Ride Sharing

### Phase 6: HLD Deep Dives
- [ ] Day 36 — Consistent Hashing & Replication
- [ ] Day 37 — Distributed Transactions
- [ ] Day 38 — News Feed
- [ ] Day 39 — Chat System
- [ ] Day 40 — Payment System (Capstone)

> Tip: `python practice.py` at the repository root shows your real progress from the guided exercises.

---

## Quick Reference: Design Patterns

Use this as a lookup card when designing any system.

| Pattern | Category | Use when... | Example in this bootcamp |
|---------|----------|-------------|--------------------------|
| **Singleton** | Creational | Only one instance should exist | ParkingLot, Library, ATM, Hotel |
| **Factory** | Creational | Create objects without specifying exact class | VehicleFactory, MemberFactory |
| **Builder** | Creational | Complex objects with many optional parts | ParkingLotBuilder, SQL QueryBuilder |
| **Adapter** | Structural | Make two incompatible interfaces work | OldDB → NewDB interface |
| **Decorator** | Structural | Add behavior without changing the class | Coffee + Milk + Sugar |
| **Facade** | Structural | Simplify a complex subsystem | VideoConverterFacade |
| **Observer** | Behavioral | Notify multiple objects about state changes | StockMarket, Library notifications |
| **Strategy** | Behavioral | Swap algorithm/behavior at runtime | FeeStrategy, CancellationPolicy |
| **Command** | Behavioral | Encapsulate operations, support undo | TextEditor undo, ATM transactions |
| **State** | Behavioral | Object changes behavior based on state | ATM states, Elevator states |
| **Template Method** | Behavioral | Define algorithm skeleton, subclasses fill steps | Chess piece moves |

---

## Quick Reference: When to Use Which Database

| Situation | Database | Why |
|-----------|----------|-----|
| Financial transactions, complex joins | PostgreSQL | ACID, strong consistency |
| User profiles, product catalogs | MongoDB | Flexible schema |
| Caching, sessions, leaderboards | Redis | In-memory, subsecond |
| Time-series, IoT, high-write | Cassandra | High write throughput |
| Social graphs, recommendations | Neo4j | Relationship queries |
| Analytics, dashboards | ClickHouse | Fast aggregations |
| Full-text search | Elasticsearch | Inverted index |
| Object/file storage | S3 | Cheap, durable, unlimited |

---

## Quick Reference: System Design Building Blocks

Every large system is assembled from these components. Know them cold.

| Component | Purpose | Common choices |
|-----------|---------|---------------|
| Load Balancer | Distribute traffic | Nginx, AWS ALB |
| Cache | Fast reads, reduce DB load | Redis, Memcached |
| Message Queue | Async, decouple services | Kafka, RabbitMQ |
| CDN | Serve static assets near users | CloudFront, Cloudflare |
| Object Storage | Files, images, videos | S3, GCS |
| Search | Full-text search | Elasticsearch |
| API Gateway | Auth, rate limit, routing | Kong, AWS API GW |
| Service Mesh | Service-to-service comms | Istio, Linkerd |

---

## LLD Practice Problems (Beyond Day 40)

After completing the bootcamp, practice these to stay sharp (movie booking, ride sharing,
notifications, LRU cache and rate limiting are covered in Phase 5):

| System | Key challenges |
|--------|---------------|
| **Food Delivery App** | Order states, driver assignment, real-time tracking |
| **Inventory Management** | Stock alerts, multi-warehouse, reservations |
| **Online Code Judge** | Sandboxed execution, test case management |
| **Distributed Task Queue** | Priority queues, retry, dead-letter |
| **Splitwise** | Expense splits, debt simplification (warm-up in Day 25) |
| **Snake & Ladder / Tic-Tac-Toe** | Turn handling, board abstractions, extensibility |
| **Vending Machine v2** | Multiple currencies, inventory restock, audit log |
| **Meeting Room Scheduler** | Interval overlap, recurring events, conflicts |
| **Logging Framework** | Levels, appenders (Chain of Responsibility), formatters |
| **Online Auction** | Bidding concurrency, auction end, sniping protection |

**For each:** Apply the 5-step framework (Requirements → Entities → Relationships → Methods → Patterns). Time yourself: 30 minutes end-to-end.

---

## HLD Practice Problems (Beyond Day 40)

| System | Scale challenge |
|--------|----------------|
| **Twitter / X** | Fan-out to millions, feed ranking (mechanics in Day 38) |
| **Instagram** | Media storage, CDN, following graph |
| **WhatsApp** | Message delivery guarantees, end-to-end encryption (mechanics in Day 39) |
| **Google Drive** | File chunking, sync, conflict resolution |
| **YouTube** | Video transcoding pipeline, adaptive bitrate |
| **Google Maps** | Graph routing, real-time traffic, geospatial index |
| **Zoom / Video Call** | WebRTC, low latency, packet loss |
| **Distributed Cache (Redis clone)** | Consistent hashing, replication (mechanics in Day 36) |
| **Search Engine** | Crawler, inverted index, ranking |
| **Ticketmaster at launch** | Virtual waiting room, hot-key contention (builds on Day 33) |

**For each:** Estimate QPS/storage, draw the architecture, identify the 3 hardest parts, deep-dive on one of them.

---

## Common Mistakes and How to Fix Them

### In LLD interviews

| Mistake | Fix |
|---------|-----|
| Jumping to code immediately | Spend 5–8 min on requirements + entities first |
| Using raw strings for state | Always use `Enum` — `"active"` → `Status.ACTIVE` |
| Public attributes everywhere | Use `_private` + `@property` for all data |
| God class doing everything | Split by Single Responsibility Principle |
| Forgetting edge cases | Ask: what if it's full? What if input is invalid? |
| Inheritance for everything | Default to composition ("has-a") |
| No patterns mentioned | State which pattern you're applying and why |

### In HLD interviews

| Mistake | Fix |
|---------|-----|
| No back-of-envelope math | Always estimate QPS, storage, bandwidth first |
| Choosing DB without justification | Say "I'm using X because access pattern is Y" |
| Skipping the read/write path | Draw both — they often require different solutions |
| One monolithic box called "Server" | Show load balancer, cache, DB separately |
| No failure discussion | Every component can fail — mention replication, retries |
| Over-engineering from the start | Start simple, scale incrementally |

---

## How to Practice for Interviews

### For LLD (30-minute session)

```
1. Pick a system from the practice list above
2. Set a timer for 30 minutes
3. Don't look at any reference — design completely on your own
4. Draw a rough class diagram (even on paper)
5. Write the 3–5 core classes
6. After timer: compare your design to what you built in this bootcamp
7. Note what you missed — add it to a "gaps" list
8. Repeat the same system next week until you can do it cleanly
```

### For HLD (45-minute session)

```
1. Pick a system from the HLD practice list
2. Set a timer for 45 minutes
3. Write it in this order:
   a. Requirements (3 min)
   b. Back-of-envelope estimates (5 min)
   c. API design (5 min)
   d. High-level diagram (10 min)
   e. Database schema (5 min)
   f. Deep dive: 2 hard problems (15 min)
   g. Review edge cases (2 min)
4. After: read an article/video about how the real system is built
   (ByteByteGo, High Scalability blog, engineering blogs)
```

### Talk out loud

System design interviews are conversations. Practice explaining your design while you draw it. If you can't explain a choice verbally, you don't understand it well enough.

---

## Recommended Resources (After Day 40)

### Books
| Book | What you'll get |
|------|----------------|
| **Designing Data-Intensive Applications** — Martin Kleppmann | The bible of distributed systems. Read chapters 5–9 first. |
| **Clean Code** — Robert C. Martin | Reinforces everything from Phase 1–2 |
| **System Design Interview Vol 1 & 2** — Alex Xu | Most practical HLD interview prep |
| **Grokking Algorithms** — Aditya Bhargava | Visual, beginner-friendly algorithms |

### Free Online
| Resource | What it's for |
|----------|--------------|
| [System Design Primer](https://github.com/donnemartin/system-design-primer) | Comprehensive free HLD guide |
| [ByteByteGo YouTube](https://www.youtube.com/@ByteByteGo) | Visual system design explanations |
| [High Scalability Blog](http://highscalability.com/) | Real architecture case studies |
| [Martin Fowler's Blog](https://martinfowler.com/) | Patterns, enterprise design |
| [Engineering Blogs](https://github.com/kilimchoi/engineering-blogs) | How Uber, Netflix, Airbnb built their systems |

### Practice Platforms
| Platform | What it's for |
|----------|--------------|
| [Pramp](https://www.pramp.com/) | Free peer mock interviews |
| [Interviewing.io](https://interviewing.io/) | Anonymous mock interviews with engineers |
| [Educative.io — Grokking System Design](https://www.educative.io/) | Structured system design course |
| [LeetCode Discuss](https://leetcode.com/discuss/) | Real interview questions shared by candidates |

---

## Python Environment Setup

```bash
# 1. Check Python version (need 3.8+)
python --version

# 2. Create a virtual environment (keep this project clean)
python -m venv venv

# 3. Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 4. Install any optional packages used in examples
pip install redis    # if you want to run Redis examples
pip install pymongo  # if you want MongoDB examples

# 5. Run any solution file
python Phase3_LLD/Day19_Parking_Lot/solution.py
```

---

## Key Python Concepts Reference

Things you'll use every day throughout this bootcamp:

```python
# Abstract base class
from abc import ABC, abstractmethod

class Animal(ABC):
    @abstractmethod
    def speak(self) -> str: pass

# Enum
from enum import Enum, auto

class Status(Enum):
    ACTIVE    = auto()
    INACTIVE  = auto()

# Dataclass (for simple data containers)
from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class Event:
    name:      str
    timestamp: datetime = field(default_factory=datetime.now)

# Property
class BankAccount:
    def __init__(self, balance: float):
        self._balance = balance

    @property
    def balance(self) -> float:
        return self._balance

    @balance.setter
    def balance(self, value: float) -> None:
        if value < 0:
            raise ValueError("Balance cannot be negative")
        self._balance = value

# Type hints (use everywhere)
from typing import Optional  # use built-in list[...] / dict[...] on Python 3.9+

def find_user(user_id: str) -> Optional[dict]:
    ...
```

---

## A Note on Consistency

Learning system design is a marathon. There will be days when:
- A concept doesn't click immediately — that's normal. Sleep on it. Re-read it tomorrow.
- You solve an exercise but your solution looks nothing like the provided one — that's fine. There are many valid designs. Compare approaches and understand the trade-offs.
- You feel like you're going too slow — you're not. Thorough understanding at Day 10 means Day 20 is easy. Rushed understanding at Day 10 means you'll hit a wall at Day 18.

The engineers who can design systems fluently aren't smarter — they've done this repeatedly until the patterns are second nature. That's what this bootcamp builds: pattern recognition through repetition.

**Start here:** `Phase1_OOP_Fundamentals/Day01_Classes_Objects/README.md`

---

*Built with consistency in mind. One day at a time.*
