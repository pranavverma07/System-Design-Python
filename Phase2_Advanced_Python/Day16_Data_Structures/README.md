# Day 16: Custom Data Structures

## Learning Objectives
By end of today you will:
- Implement Linked List, Stack, and Queue from scratch
- Understand how these are used in system design
- Use all OOP concepts you've learned (classes, encapsulation, magic methods)
- Know Python's built-in equivalents

---

## Why Build from Scratch?

System design interviews often ask you to model things that behave like these structures:
- **Task queue** (message broker) → Queue
- **Browser history** (undo/redo) → Stack
- **LRU Cache** → Doubly Linked List
- **Playlist** → Circular Linked List

Building them yourself also reinforces every OOP concept from Phase 1.

---

## 1. Singly Linked List

```python
class Node:
    def __init__(self, data):
        self.data = data
        self.next = None   # pointer to next node

    def __repr__(self):
        return f"Node({self.data})"


class LinkedList:

    def __init__(self):
        self._head = None
        self._size = 0

    # ---- Insertion ----
    def append(self, data):
        """Add to the end — O(n)."""
        new_node = Node(data)
        if not self._head:
            self._head = new_node
        else:
            current = self._head
            while current.next:
                current = current.next
            current.next = new_node
        self._size += 1

    def prepend(self, data):
        """Add to the front — O(1)."""
        new_node = Node(data)
        new_node.next = self._head
        self._head    = new_node
        self._size += 1

    def insert_at(self, index, data):
        """Insert at a specific position — O(n)."""
        if index < 0 or index > self._size:
            raise IndexError("Index out of range")
        if index == 0:
            self.prepend(data)
            return
        new_node = Node(data)
        current  = self._head
        for _ in range(index - 1):
            current = current.next
        new_node.next = current.next
        current.next  = new_node
        self._size += 1

    # ---- Deletion ----
    def remove(self, data):
        """Remove first occurrence of data — O(n)."""
        if not self._head:
            return
        if self._head.data == data:
            self._head = self._head.next
            self._size -= 1
            return
        current = self._head
        while current.next:
            if current.next.data == data:
                current.next = current.next.next
                self._size -= 1
                return
            current = current.next
        raise ValueError(f"{data} not found in list")

    # ---- Search ----
    def find(self, data):
        """Returns index of first match — O(n)."""
        current = self._head
        index   = 0
        while current:
            if current.data == data:
                return index
            current = current.next
            index  += 1
        return -1

    # ---- Utilities ----
    def reverse(self):
        """Reverse the list in-place — O(n)."""
        prev    = None
        current = self._head
        while current:
            next_node    = current.next
            current.next = prev
            prev         = current
            current      = next_node
        self._head = prev

    # ---- Magic methods ----
    def __len__(self):
        return self._size

    def __iter__(self):
        current = self._head
        while current:
            yield current.data
            current = current.next

    def __contains__(self, data):
        return self.find(data) != -1

    def __getitem__(self, index):
        if index < 0:
            index += self._size
        if index < 0 or index >= self._size:
            raise IndexError("Index out of range")
        current = self._head
        for _ in range(index):
            current = current.next
        return current.data

    def __repr__(self):
        nodes = " → ".join(str(d) for d in self)
        return f"LinkedList([{nodes}])"


ll = LinkedList()
ll.append(1)
ll.append(2)
ll.append(3)
ll.prepend(0)
ll.insert_at(2, 1.5)
print(ll)            # LinkedList([0 → 1 → 1.5 → 2 → 3])
print(len(ll))       # 5
print(ll[2])         # 1.5
print(2 in ll)       # True

ll.remove(1.5)
ll.reverse()
print(ll)            # LinkedList([3 → 2 → 1 → 0])

for item in ll:
    print(item, end=" ")
```

---

## 2. Stack (LIFO)

Stack = "Last In, First Out". Like a stack of plates — you take from the top.

```python
class Stack:
    def __init__(self, max_size=None):
        self._items    = []
        self._max_size = max_size

    def push(self, item):
        if self._max_size and len(self._items) >= self._max_size:
            raise OverflowError("Stack is full")
        self._items.append(item)

    def pop(self):
        if self.is_empty():
            raise IndexError("Pop from empty stack")
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            raise IndexError("Peek at empty stack")
        return self._items[-1]

    def is_empty(self):
        return len(self._items) == 0

    def __len__(self):    return len(self._items)
    def __bool__(self):   return not self.is_empty()
    def __repr__(self):   return f"Stack({self._items})"


# Real use case: Check balanced parentheses
def is_balanced(expression):
    stack  = Stack()
    pairs  = {")": "(", "}": "{", "]": "["}
    for ch in expression:
        if ch in "({[":
            stack.push(ch)
        elif ch in ")}]":
            if stack.is_empty() or stack.pop() != pairs[ch]:
                return False
    return stack.is_empty()


print(is_balanced("({[]})"))   # True
print(is_balanced("({[})"))    # False
print(is_balanced("((()))"))   # True

# Real use case: Undo history
history = Stack()
text    = ""
for ch in "Hello":
    text += ch
    history.push(text)

print("Typing:", text)
while history:
    text = history.pop()
    print("Undo →", repr(text))
```

---

## 3. Queue (FIFO)

Queue = "First In, First Out". Like a line at a ticket counter.

```python
from collections import deque


class Queue:
    def __init__(self, max_size=None):
        self._items    = deque()   # deque for O(1) popleft
        self._max_size = max_size

    def enqueue(self, item):
        if self._max_size and len(self._items) >= self._max_size:
            raise OverflowError("Queue is full")
        self._items.append(item)

    def dequeue(self):
        if self.is_empty():
            raise IndexError("Dequeue from empty queue")
        return self._items.popleft()

    def front(self):
        if self.is_empty():
            raise IndexError("Empty queue")
        return self._items[0]

    def rear(self):
        if self.is_empty():
            raise IndexError("Empty queue")
        return self._items[-1]

    def is_empty(self):
        return len(self._items) == 0

    def __len__(self):
        return len(self._items)

    def __repr__(self):
        return f"Queue(front→{list(self._items)}←rear)"


# Real use case: Task processing queue
class TaskQueue:
    def __init__(self):
        self._queue = Queue()

    def add_task(self, task_name, priority=1):
        self._queue.enqueue({"name": task_name, "priority": priority})
        print(f"Added task: {task_name}")

    def process_next(self):
        if not self._queue.is_empty():
            task = self._queue.dequeue()
            print(f"Processing: {task['name']}")
            return task
        print("No tasks to process")
        return None

    def show(self):
        print(f"Queue: {len(self._queue)} tasks pending")


tq = TaskQueue()
tq.add_task("Send welcome email")
tq.add_task("Generate monthly report")
tq.add_task("Backup database")

tq.show()
tq.process_next()
tq.process_next()
tq.show()
```

---

## 4. Doubly Linked List (for LRU Cache)

```python
class DNode:
    def __init__(self, key, value):
        self.key   = key
        self.value = value
        self.prev  = None
        self.next  = None


class LRUCache:
    """Least Recently Used cache — O(1) get and put."""

    def __init__(self, capacity):
        self.capacity = capacity
        self._cache   = {}     # key → DNode
        # Sentinel nodes — never removed, simplify edge cases
        self._head = DNode(None, None)   # least recently used end
        self._tail = DNode(None, None)   # most recently used end
        self._head.next = self._tail
        self._tail.prev = self._head

    def _remove(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_to_tail(self, node):
        node.prev = self._tail.prev
        node.next = self._tail
        self._tail.prev.next = node
        self._tail.prev = node

    def get(self, key):
        if key not in self._cache:
            return -1
        node = self._cache[key]
        self._remove(node)
        self._add_to_tail(node)   # move to most-recently-used position
        return node.value

    def put(self, key, value):
        if key in self._cache:
            self._remove(self._cache[key])
        node = DNode(key, value)
        self._cache[key] = node
        self._add_to_tail(node)
        if len(self._cache) > self.capacity:
            # Remove LRU (head.next)
            lru = self._head.next
            self._remove(lru)
            del self._cache[lru.key]
            print(f"Evicted: {lru.key}")

    def __repr__(self):
        nodes, cur = [], self._head.next
        while cur != self._tail:
            nodes.append(f"{cur.key}:{cur.value}")
            cur = cur.next
        return f"LRU[{' → '.join(nodes)}] (head→tail = LRU→MRU)"


cache = LRUCache(3)
cache.put("a", 1)
cache.put("b", 2)
cache.put("c", 3)
print(cache)

cache.get("a")      # "a" is now most recently used
cache.put("d", 4)   # evicts "b" (LRU)
print(cache)

print(cache.get("b"))   # -1 — evicted
print(cache.get("a"))   # 1
```

---

## Key Takeaways

| Structure | Order | Main Ops | Use In System Design |
|-----------|-------|----------|---------------------|
| Linked List | Any | O(1) prepend, O(n) search | LRU cache, playlist |
| Stack | LIFO | O(1) push/pop | Undo/redo, call stack, expression eval |
| Queue | FIFO | O(1) enqueue/dequeue | Task queues, BFS, rate limiting |
| Doubly Linked List | Any | O(1) remove (with pointer) | LRU/MRU cache, browser history |

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase2_Advanced_Python/Day16_Data_Structures
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 17: Trees & Graphs** — Binary Search Trees, BFS, DFS — the structures that power search, routing, and hierarchy modeling.
