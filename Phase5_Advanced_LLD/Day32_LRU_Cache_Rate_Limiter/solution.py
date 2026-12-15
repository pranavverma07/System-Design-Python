"""
Day 32 — Reference implementation: LRU/LFU cache + pluggable rate limiter.

Run:  python solution.py
Read this AFTER finishing the guided practice exercises for today.
"""

import threading
import time
from abc import ABC, abstractmethod
from collections import OrderedDict, defaultdict, deque


# =============================================================================
# Part 1 — Caches behind one interface (Strategy for eviction)
# =============================================================================

class Cache(ABC):
    @abstractmethod
    def get(self, key): ...

    @abstractmethod
    def put(self, key, value): ...


class _Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key=None, value=None):
        self.key, self.value = key, value
        self.prev = self.next = None


class _DoublyLinkedList:
    def __init__(self):
        self.head, self.tail = _Node(), _Node()           # sentinels
        self.head.next, self.tail.prev = self.tail, self.head
        self.size = 0

    def add_front(self, node):
        node.prev, node.next = self.head, self.head.next
        self.head.next.prev = node
        self.head.next = node
        self.size += 1

    def remove(self, node):
        node.prev.next, node.next.prev = node.next, node.prev
        self.size -= 1

    def pop_back(self):
        if self.size == 0:
            return None
        node = self.tail.prev
        self.remove(node)
        return node


class LRUCache(Cache):
    """O(1) LRU. Thread-safe: even get() mutates the recency list."""

    def __init__(self, capacity):
        self.capacity = capacity
        self._map = {}
        self._list = _DoublyLinkedList()
        self._lock = threading.Lock()

    def get(self, key):
        with self._lock:
            node = self._map.get(key)
            if node is None:
                return None
            self._list.remove(node)
            self._list.add_front(node)
            return node.value

    def put(self, key, value):
        with self._lock:
            node = self._map.get(key)
            if node is not None:
                node.value = value
                self._list.remove(node)
                self._list.add_front(node)
                return
            if len(self._map) >= self.capacity:
                evicted = self._list.pop_back()
                del self._map[evicted.key]
            node = _Node(key, value)
            self._list.add_front(node)
            self._map[key] = node


class LFUCache(Cache):
    """O(1) LFU with LRU tie-breaking (frequency buckets + min_freq)."""

    def __init__(self, capacity):
        self.capacity = capacity
        self._vals, self._freq = {}, {}
        self._buckets = defaultdict(OrderedDict)
        self._min = 0

    def _bump(self, key):
        f = self._freq[key]
        del self._buckets[f][key]
        if not self._buckets[f]:
            del self._buckets[f]
            if self._min == f:
                self._min += 1
        self._freq[key] = f + 1
        self._buckets[f + 1][key] = None

    def get(self, key):
        if key not in self._vals:
            return None
        self._bump(key)
        return self._vals[key]

    def put(self, key, value):
        if self.capacity <= 0:
            return
        if key in self._vals:
            self._vals[key] = value
            self._bump(key)
            return
        if len(self._vals) >= self.capacity:
            old, _ = self._buckets[self._min].popitem(last=False)
            if not self._buckets[self._min]:
                del self._buckets[self._min]
            del self._vals[old], self._freq[old]
        self._vals[key], self._freq[key] = value, 1
        self._buckets[1][key] = None
        self._min = 1


# =============================================================================
# Part 2 — Rate limiter: algorithms (Strategy) + facade
# =============================================================================

class RateLimitAlgorithm(ABC):
    @abstractmethod
    def allow(self, client_id) -> bool: ...


class FixedWindow(RateLimitAlgorithm):
    def __init__(self, limit, window, clock=time.time):
        self.limit, self.window, self.clock = limit, window, clock
        self._state = {}

    def allow(self, client_id):
        idx = int(self.clock() // self.window)
        stored, count = self._state.get(client_id, (idx, 0))
        count = count if stored == idx else 0
        if count >= self.limit:
            return False
        self._state[client_id] = (idx, count + 1)
        return True


class SlidingLog(RateLimitAlgorithm):
    def __init__(self, limit, window, clock=time.time):
        self.limit, self.window, self.clock = limit, window, clock
        self._logs = defaultdict(deque)

    def allow(self, client_id):
        now, log = self.clock(), self._logs[client_id]
        while log and log[0] <= now - self.window:
            log.popleft()
        if len(log) < self.limit:
            log.append(now)
            return True
        return False


class TokenBucket(RateLimitAlgorithm):
    def __init__(self, capacity, refill_per_sec, clock=time.time):
        self.capacity, self.rate, self.clock = capacity, refill_per_sec, clock
        self._state = {}                        # client -> (tokens, last)

    def allow(self, client_id):
        now = self.clock()
        tokens, last = self._state.get(client_id, (self.capacity, now))
        tokens = min(self.capacity, tokens + (now - last) * self.rate)
        if tokens >= 1:
            self._state[client_id] = (tokens - 1, now)
            return True
        self._state[client_id] = (tokens, now)
        return False


class RateLimiter:
    """Facade used by the API layer: tier lookup, algorithm per tier, stats, fail-open."""

    def __init__(self, tier_of, algorithms, fail_open=True):
        self._tier_of = tier_of
        self._algorithms = algorithms
        self._fail_open = fail_open
        self.rejected = defaultdict(int)

    def check(self, client_id):
        try:
            allowed = self._algorithms[self._tier_of(client_id)].allow(client_id)
        except Exception:
            allowed = self._fail_open           # limiter broken? don't take the product down
        if not allowed:
            self.rejected[client_id] += 1
        return {"status": 200 if allowed else 429}


# =============================================================================
# Demo
# =============================================================================

if __name__ == "__main__":
    print("=== LRU vs LFU on a scan ===")
    lru, lfu = LRUCache(3), LFUCache(3)
    for cache in (lru, lfu):
        for _ in range(5):                       # 'hot' becomes popular
            cache.put("hot", 1); cache.get("hot")
        for i in range(3):                       # a one-time scan of cold keys
            cache.put(f"cold{i}", i)
    print("LRU still has 'hot'?", lru.get("hot") is not None)   # False: the scan flushed it
    print("LFU still has 'hot'?", lfu.get("hot") is not None)   # True: frequency protected it

    print("\n=== Rate limiter tiers ===")
    tiers = {"free-user": "free", "pro-user": "pro"}
    limiter = RateLimiter(tiers.get, {
        "free": FixedWindow(limit=3, window=60),
        "pro": TokenBucket(capacity=10, refill_per_sec=5),
    })
    for user in ("free-user", "pro-user"):
        codes = [limiter.check(user)["status"] for _ in range(6)]
        print(f"{user:10s} -> {codes}")
    print("rejections:", dict(limiter.rejected))
