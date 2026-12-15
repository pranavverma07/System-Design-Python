# Day 9: Magic / Dunder Methods

## Learning Objectives
By end of today you will:
- Understand what dunder (double underscore) methods are
- Implement the most important magic methods
- Make your objects work with Python's built-in functions and operators
- Know which magic method corresponds to which operation

---

## What Are Magic Methods?

Magic methods (also called **dunder methods** — double underscore) are special methods Python calls automatically when you use certain operations or built-in functions on your objects.

```python
a = 3
b = 4
a + b   # Python actually calls: int.__add__(a, b)

s1 = "hello"
s2 = " world"
s1 + s2  # Python calls: str.__add__(s1, s2)
```

You can define these same methods on your own classes.

---

## The Most Important Magic Methods

### `__str__` and `__repr__`

```python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __str__(self):
        return f"Point({self.x}, {self.y})"

    def __repr__(self):
        return f"Point(x={self.x}, y={self.y})"


p = Point(3, 4)

print(p)          # calls __str__ → Point(3, 4)
print(str(p))     # calls __str__ → Point(3, 4)
print(repr(p))    # calls __repr__ → Point(x=3, y=4)
print(f"{p}")     # calls __str__ → Point(3, 4)

# In a list/dict, Python uses __repr__
print([p, Point(1, 2)])   # [Point(x=3, y=4), Point(x=1, y=2)]
```

**Rule:**
- `__str__`: human-readable, for `print()` and `str()`
- `__repr__`: developer-readable, for debugging; should ideally let you recreate the object
- If only one is defined, `__repr__` is used as fallback for both

---

### Comparison Operators

```python
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    def __eq__(self, other):     # ==
        return self.celsius == other.celsius

    def __lt__(self, other):     # <
        return self.celsius < other.celsius

    def __le__(self, other):     # <=
        return self.celsius <= other.celsius

    def __gt__(self, other):     # >
        return self.celsius > other.celsius

    def __ge__(self, other):     # >=
        return self.celsius >= other.celsius

    def __ne__(self, other):     # !=
        return self.celsius != other.celsius

    def __repr__(self):
        return f"{self.celsius}°C"


t1 = Temperature(20)
t2 = Temperature(30)
t3 = Temperature(20)

print(t1 == t3)    # True
print(t1 < t2)     # True
print(t2 > t1)     # True
print(sorted([t2, t1, Temperature(25)]))  # [20°C, 25°C, 30°C]
print(min(t1, t2)) # 20°C
print(max(t1, t2)) # 30°C
```

**Shortcut:** Use `functools.total_ordering` — define `__eq__` and ONE of `__lt__`, `__gt__`, etc., and Python derives the rest:

```python
from functools import total_ordering

@total_ordering
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    def __eq__(self, other):
        return self.celsius == other.celsius

    def __lt__(self, other):
        return self.celsius < other.celsius

    def __repr__(self):
        return f"{self.celsius}°C"

# Now <, <=, >, >=, == all work automatically!
```

---

### Arithmetic Operators

```python
class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __add__(self, other):       # v1 + v2
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):       # v1 - v2
        return Vector(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar):      # v * 3
        return Vector(self.x * scalar, self.y * scalar)

    def __rmul__(self, scalar):     # 3 * v  (reversed)
        return self.__mul__(scalar)

    def __neg__(self):              # -v
        return Vector(-self.x, -self.y)

    def __abs__(self):              # abs(v) — magnitude
        return (self.x ** 2 + self.y ** 2) ** 0.5

    def __repr__(self):
        return f"Vector({self.x}, {self.y})"


v1 = Vector(1, 2)
v2 = Vector(3, 4)

print(v1 + v2)    # Vector(4, 6)
print(v2 - v1)    # Vector(2, 2)
print(v1 * 3)     # Vector(3, 6)
print(3 * v1)     # Vector(3, 6)  ← uses __rmul__
print(-v1)        # Vector(-1, -2)
print(abs(v2))    # 5.0
```

---

### Container-Like Behavior

```python
class Playlist:
    def __init__(self, name):
        self.name  = name
        self._songs = []

    def add(self, song):
        self._songs.append(song)

    def __len__(self):              # len(playlist)
        return len(self._songs)

    def __getitem__(self, index):   # playlist[0]
        return self._songs[index]

    def __setitem__(self, index, value):   # playlist[0] = "new song"
        self._songs[index] = value

    def __delitem__(self, index):   # del playlist[0]
        del self._songs[index]

    def __contains__(self, item):   # "song" in playlist
        return item in self._songs

    def __iter__(self):             # for song in playlist
        return iter(self._songs)

    def __repr__(self):
        return f"Playlist('{self.name}', {self._songs})"


p = Playlist("Chill Vibes")
p.add("Blinding Lights")
p.add("Levitating")
p.add("Stay")

print(len(p))                      # 3
print(p[0])                        # Blinding Lights
print("Stay" in p)                 # True
print("Bohemian Rhapsody" in p)    # False

for song in p:
    print(f"  ♪ {song}")

p[0] = "Shape of You"
print(p)
```

---

### Context Manager: `__enter__` and `__exit__`

This enables the `with` statement on your objects:

```python
class DatabaseConnection:
    def __init__(self, db_name):
        self.db_name    = db_name
        self.connection = None

    def __enter__(self):
        print(f"Connecting to {self.db_name}...")
        self.connection = f"conn_{self.db_name}"
        return self   # returned to the `as` variable

    def __exit__(self, exc_type, exc_val, exc_tb):
        print(f"Closing connection to {self.db_name}")
        self.connection = None
        if exc_type:
            print(f"Exception occurred: {exc_val}")
        return False   # don't suppress exceptions

    def query(self, sql):
        if not self.connection:
            raise RuntimeError("Not connected!")
        print(f"Executing: {sql}")


with DatabaseConnection("production") as db:
    db.query("SELECT * FROM users")
    db.query("SELECT * FROM orders")
# Connection is automatically closed even if an error occurs!
```

---

### `__call__` — Make Objects Callable

```python
class Multiplier:
    def __init__(self, factor):
        self.factor = factor

    def __call__(self, value):
        return value * self.factor


double = Multiplier(2)
triple = Multiplier(3)

print(double(5))    # 10  ← calling the object like a function
print(triple(5))    # 15
print(callable(double))   # True
```

---

## Reference Table

| Magic Method | Triggered By |
|-------------|--------------|
| `__init__` | `ClassName()` |
| `__str__` | `str(obj)`, `print(obj)`, f-string |
| `__repr__` | `repr(obj)`, debugging |
| `__len__` | `len(obj)` |
| `__eq__` | `obj == other` |
| `__lt__` | `obj < other` |
| `__add__` | `obj + other` |
| `__sub__` | `obj - other` |
| `__mul__` | `obj * other` |
| `__getitem__` | `obj[key]` |
| `__setitem__` | `obj[key] = value` |
| `__contains__` | `item in obj` |
| `__iter__` | `for x in obj` |
| `__enter__` | `with obj as x:` |
| `__exit__` | end of `with` block |
| `__call__` | `obj()` |
| `__bool__` | `bool(obj)`, `if obj:` |
| `__hash__` | `hash(obj)` |

---

## Key Takeaways

1. Magic methods let your objects integrate seamlessly with Python's syntax and built-ins
2. Always implement `__repr__` — it makes debugging vastly easier
3. If you implement `__eq__`, you should implement `__hash__` too (or set `__hash__ = None`)
4. `__enter__`/`__exit__` enable the `with` statement — use for resource management
5. `__call__` makes objects behave like functions — used in design patterns like Strategy

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase1_OOP_Fundamentals/Day09_Magic_Methods
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 10: Properties, Getters & Setters** — The Pythonic way to control attribute access with `@property`, `@setter`, and `@deleter` — cleaner than writing `get_x()` and `set_x()` methods.
