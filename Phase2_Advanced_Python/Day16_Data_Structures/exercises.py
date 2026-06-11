"""
Day 16 Exercises: Custom Data Structures
==========================================
Implement each structure using Node classes and proper OOP.
Add __len__, __iter__, __contains__, __repr__ where applicable.
"""


# =============================================================================
# Exercise 1: Enhanced Stack (Easy)
# =============================================================================
# Build a `Stack` class with:
#   push(item), pop(), peek(), is_empty()
#   __len__, __bool__, __repr__
#   max_item(self)  → returns max item without removing
#   min_item(self)  → returns min item without removing
#   to_list(self)   → returns copy as list (top of stack first)
#
# Then solve these problems using your Stack:
#   a) Reverse a string using a stack
#   b) Evaluate a simple postfix expression like "3 4 + 5 * 2 -"
#      Operators: +, -, *, /
#   c) Check if parentheses are balanced in: "({[]})", "(]", "((("

# --- Your code here ---


# =============================================================================
# Exercise 2: Circular Queue (Medium)
# =============================================================================
# Implement a CIRCULAR Queue with a fixed-size array (no deque):
#   __init__(self, capacity)   → creates fixed-size array
#   enqueue(self, item)        → adds to rear; raises if full
#   dequeue(self)              → removes from front; raises if empty
#   front(self)                → peeks at front
#   rear(self)                 → peeks at rear
#   is_full(self)
#   is_empty(self)
#   __len__, __repr__
#
# Hint: use self._front, self._rear, self._count
# Wrap around using modulo: self._rear = (self._rear + 1) % capacity
#
# Test: Create queue of capacity 4.
#       Enqueue 1,2,3,4. Try enqueueing 5 (should fail).
#       Dequeue 1,2. Enqueue 5,6 (wraps around).
#       Show queue contents.

# --- Your code here ---


# =============================================================================
# Exercise 3: Binary Search Tree (Medium)
# =============================================================================
# Implement a BST:
#   TreeNode(value)
#   BST:
#     insert(value)        → O(log n) average
#     search(value)        → returns True/False
#     delete(value)        → proper BST deletion (handle 3 cases)
#     inorder(self)        → returns sorted list (left → root → right)
#     preorder(self)       → returns list (root → left → right)
#     height(self)         → returns height of tree
#     min_val(self)        → smallest value (leftmost node)
#     max_val(self)        → largest value (rightmost node)
#     __contains__         → value in bst
#     __len__              → number of nodes
#     __repr__             → shows inorder list
#
# Insert: 5, 3, 7, 1, 4, 6, 8
# Test: search for 4, 9. Delete 3. Show inorder after deletion.

# --- Your code here ---


# =============================================================================
# Exercise 4: LRU Cache from Scratch (Hard)
# =============================================================================
# Build a complete LRU (Least Recently Used) Cache:
#   - Fixed capacity
#   - O(1) get and put operations
#   - Evicts least recently used item when full
#
#   DNode(key, value)  → doubly linked list node
#   LRUCache(capacity)
#     get(key)        → returns value or -1; moves to MRU position
#     put(key, value) → adds/updates; evicts LRU if over capacity
#     contains(key)   → True/False
#     size(self)      → current number of entries
#     show(self)      → prints cache from LRU to MRU
#     clear(self)     → empties the cache
#
#   Also add hit_rate tracking:
#     _hits, _misses class variables per instance
#     hit_rate(self) → returns percentage of cache hits
#
# Test with capacity 3:
#   put a=1, b=2, c=3
#   get a (hit), get d (miss)
#   put d=4 → evicts b (LRU)
#   Show hit rate, show cache state

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

class Stack:
    def __init__(self):
        self._items = []

    def push(self, item):
        self._items.append(item)

    def pop(self):
        if self.is_empty():
            raise IndexError("Pop from empty stack")
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            raise IndexError("Empty stack")
        return self._items[-1]

    def is_empty(self): return len(self._items) == 0
    def max_item(self): return max(self._items) if self._items else None
    def min_item(self): return min(self._items) if self._items else None
    def to_list(self):  return self._items[::-1]

    def __len__(self): return len(self._items)
    def __bool__(self): return not self.is_empty()
    def __repr__(self): return f"Stack({self._items}, top→)"


def reverse_string(s):
    stack = Stack()
    for ch in s: stack.push(ch)
    return "".join(stack.pop() for _ in range(len(stack)))

def eval_postfix(expr):
    stack = Stack()
    for token in expr.split():
        if token in "+-*/":
            b, a = stack.pop(), stack.pop()
            if token == "+": stack.push(a + b)
            elif token == "-": stack.push(a - b)
            elif token == "*": stack.push(a * b)
            elif token == "/": stack.push(a / b)
        else:
            stack.push(float(token))
    return stack.pop()

def is_balanced(expr):
    stack  = Stack()
    pairs  = {")": "(", "}": "{", "]": "["}
    for ch in expr:
        if ch in "({[": stack.push(ch)
        elif ch in ")}]":
            if stack.is_empty() or stack.pop() != pairs[ch]: return False
    return stack.is_empty()


print(reverse_string("Hello World"))
print(eval_postfix("3 4 + 5 * 2 -"))  # (3+4)*5 - 2 = 33
for expr in ["({[]})", "(]", "((("]:
    print(f"'{expr}': {is_balanced(expr)}")
"""

"""
# ---- Solution 3 (BST) ----

class TreeNode:
    def __init__(self, value):
        self.value = value
        self.left  = None
        self.right = None

class BST:
    def __init__(self):
        self._root = None
        self._size = 0

    def insert(self, value):
        self._root = self._insert(self._root, value)

    def _insert(self, node, value):
        if not node:
            self._size += 1
            return TreeNode(value)
        if value < node.value:
            node.left  = self._insert(node.left, value)
        elif value > node.value:
            node.right = self._insert(node.right, value)
        return node

    def search(self, value):
        return self._search(self._root, value)

    def _search(self, node, value):
        if not node: return False
        if value == node.value: return True
        if value < node.value: return self._search(node.left, value)
        return self._search(node.right, value)

    def inorder(self):
        result = []
        def _inorder(node):
            if node:
                _inorder(node.left)
                result.append(node.value)
                _inorder(node.right)
        _inorder(self._root)
        return result

    def min_val(self):
        node = self._root
        while node and node.left:
            node = node.left
        return node.value if node else None

    def max_val(self):
        node = self._root
        while node and node.right:
            node = node.right
        return node.value if node else None

    def height(self):
        def _height(node):
            if not node: return 0
            return 1 + max(_height(node.left), _height(node.right))
        return _height(self._root)

    def __contains__(self, value): return self.search(value)
    def __len__(self): return self._size
    def __repr__(self): return f"BST(inorder={self.inorder()})"


bst = BST()
for v in [5, 3, 7, 1, 4, 6, 8]:
    bst.insert(v)

print(bst)
print(f"Search 4: {4 in bst}")
print(f"Search 9: {9 in bst}")
print(f"Min: {bst.min_val()}, Max: {bst.max_val()}, Height: {bst.height()}")
"""

"""
# ---- Solution 4 ----

class DNode:
    def __init__(self, key, value):
        self.key   = key
        self.value = value
        self.prev  = None
        self.next  = None

class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self._cache   = {}
        self._hits    = 0
        self._misses  = 0
        self._head = DNode(None, None)
        self._tail = DNode(None, None)
        self._head.next = self._tail
        self._tail.prev = self._head

    def _remove(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_to_tail(self, node):
        node.prev          = self._tail.prev
        node.next          = self._tail
        self._tail.prev.next = node
        self._tail.prev    = node

    def get(self, key):
        if key not in self._cache:
            self._misses += 1
            return -1
        self._hits += 1
        node = self._cache[key]
        self._remove(node)
        self._add_to_tail(node)
        return node.value

    def put(self, key, value):
        if key in self._cache:
            self._remove(self._cache[key])
        node = DNode(key, value)
        self._cache[key] = node
        self._add_to_tail(node)
        if len(self._cache) > self.capacity:
            lru = self._head.next
            self._remove(lru)
            del self._cache[lru.key]
            print(f"Evicted: key={lru.key}")

    def hit_rate(self):
        total = self._hits + self._misses
        return (self._hits / total * 100) if total else 0.0

    def size(self): return len(self._cache)

    def show(self):
        nodes, cur = [], self._head.next
        while cur != self._tail:
            nodes.append(f"{cur.key}={cur.value}")
            cur = cur.next
        print(f"Cache [LRU→MRU]: {' → '.join(nodes)}")


cache = LRUCache(3)
cache.put("a", 1); cache.put("b", 2); cache.put("c", 3)
cache.show()

cache.get("a")
cache.get("d")   # miss
cache.put("d", 4)  # evicts b
cache.show()

print(f"Hit rate: {cache.hit_rate():.1f}%")
"""
