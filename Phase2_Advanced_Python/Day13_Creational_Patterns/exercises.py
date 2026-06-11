"""
Day 13 Exercises: Creational Patterns
=======================================
Implement each pattern from scratch.
"""


# =============================================================================
# Exercise 1: Config Manager Singleton (Easy)
# =============================================================================
# Create a `ConfigManager` Singleton that:
#   - Stores key-value config settings (dict)
#   - Can only have ONE instance ever
#   - set(key, value) → stores config
#   - get(key, default=None) → retrieves config
#   - load_defaults() → sets: debug=False, max_retries=3, timeout=30, env="production"
#   - show_all() → prints all settings
#
# Test: create ConfigManager from 3 different "places" — verify all are the same object.
# Set a value via one reference, read it via another.

# --- Your code here ---


# =============================================================================
# Exercise 2: Shape Factory (Medium)
# =============================================================================
# Build a `ShapeFactory` that:
#   - Has a class-level registry dict mapping name → class
#   - create(shape_type, **kwargs) classmethod → creates and returns the shape
#   - register(name, shape_class) classmethod → adds new shape to registry
#   - available_shapes() classmethod → returns list of registered shape names
#
# Register: "circle" → Circle, "rectangle" → Rectangle, "triangle" → Triangle
# Each shape has area() and perimeter() and __str__().
#
# Test:
#   factory.create("circle", radius=5)
#   factory.create("rectangle", width=4, height=6)
#   Register a new "square" type (Square class with side) without modifying factory
#   Create a square via factory

# --- Your code here ---


# =============================================================================
# Exercise 3: Query Builder (Medium)
# =============================================================================
# Build a SQL Query Builder using the Builder pattern:
#   QueryBuilder:
#     select(self, *columns)        → sets columns (default: "*")
#     from_table(self, table)       → sets table
#     where(self, condition)        → adds WHERE condition (multiple allowed)
#     order_by(self, column, desc=False) → sets ORDER BY
#     limit(self, n)                → sets LIMIT
#     build(self)                   → returns SQL string
#                                     validates: table must be set
#
# Build these queries:
#   SELECT * FROM users WHERE age > 18 ORDER BY name LIMIT 10
#   SELECT name, email FROM customers WHERE country = 'IN' AND active = 1
#   SELECT id, amount FROM orders WHERE status = 'pending' ORDER BY amount DESC

# --- Your code here ---


# =============================================================================
# Exercise 4: HTTP Request Builder (Hard)
# =============================================================================
# Build a complete HTTP Request Builder:
#
#   HTTPRequest (the product)
#     method, url, headers (dict), params (dict), body, timeout
#     __str__(self) → formatted request representation
#
#   HTTPRequestBuilder:
#     method(self, m)              → GET, POST, PUT, DELETE, PATCH
#     url(self, url)               → sets URL
#     header(self, key, value)     → adds one header
#     headers(self, headers_dict)  → adds multiple headers
#     param(self, key, value)      → adds query param
#     body(self, data)             → sets request body
#     timeout(self, seconds)       → sets timeout (default 30)
#     auth_bearer(self, token)     → adds Authorization: Bearer {token}
#     content_type(self, ct)       → adds Content-Type header
#     build(self)                  → validates (url and method required) and returns HTTPRequest
#
#   HTTPClient (uses the builder):
#     get(self, url)    → uses builder to create GET request, "sends" it
#     post(self, url, body) → creates POST request
#     __call__(self)    → returns an HTTPRequestBuilder (makes client callable)
#
# Test: Build 3 different requests using method chaining. Use the director to build common requests.

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

class ConfigManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._config = {}
        return cls._instance

    def set(self, key, value):
        self._config[key] = value

    def get(self, key, default=None):
        return self._config.get(key, default)

    def load_defaults(self):
        defaults = {"debug": False, "max_retries": 3, "timeout": 30, "env": "production"}
        self._config.update(defaults)

    def show_all(self):
        print("=== Config ===")
        for k, v in self._config.items():
            print(f"  {k} = {v}")


# Simulate 3 different "modules" getting the config
config_a = ConfigManager()
config_b = ConfigManager()
config_c = ConfigManager()

print(f"Same instance: {config_a is config_b is config_c}")  # True

config_a.load_defaults()
config_b.set("debug", True)     # set via config_b
print(config_c.get("debug"))    # True — same object!
config_c.show_all()
"""

"""
# ---- Solution 2 ----

import math

class Circle:
    def __init__(self, radius):
        self.radius = radius
    def area(self): return math.pi * self.radius ** 2
    def perimeter(self): return 2 * math.pi * self.radius
    def __str__(self): return f"Circle(r={self.radius})"

class Rectangle:
    def __init__(self, width, height):
        self.width, self.height = width, height
    def area(self): return self.width * self.height
    def perimeter(self): return 2 * (self.width + self.height)
    def __str__(self): return f"Rectangle({self.width}x{self.height})"

class Triangle:
    def __init__(self, a, b, c):
        self.a, self.b, self.c = a, b, c
    def area(self):
        s = (self.a + self.b + self.c) / 2
        return math.sqrt(s * (s-self.a) * (s-self.b) * (s-self.c))
    def perimeter(self): return self.a + self.b + self.c
    def __str__(self): return f"Triangle({self.a},{self.b},{self.c})"

class Square:
    def __init__(self, side):
        self.side = side
    def area(self): return self.side ** 2
    def perimeter(self): return 4 * self.side
    def __str__(self): return f"Square(side={self.side})"


class ShapeFactory:
    _registry = {
        "circle":    Circle,
        "rectangle": Rectangle,
        "triangle":  Triangle,
    }

    @classmethod
    def create(cls, shape_type, **kwargs):
        if shape_type not in cls._registry:
            raise ValueError(f"Unknown shape: {shape_type}. Available: {cls.available_shapes()}")
        return cls._registry[shape_type](**kwargs)

    @classmethod
    def register(cls, name, shape_class):
        cls._registry[name] = shape_class

    @classmethod
    def available_shapes(cls):
        return list(cls._registry.keys())


c = ShapeFactory.create("circle", radius=5)
r = ShapeFactory.create("rectangle", width=4, height=6)
print(c, f"area={c.area():.2f}")
print(r, f"area={r.area():.2f}")

ShapeFactory.register("square", Square)
s = ShapeFactory.create("square", side=7)
print(s, f"area={s.area()}")
print("Available:", ShapeFactory.available_shapes())
"""

"""
# ---- Solution 3 ----

class QueryBuilder:
    def __init__(self):
        self._reset()

    def _reset(self):
        self._columns   = ["*"]
        self._table     = None
        self._wheres    = []
        self._order_col = None
        self._order_desc = False
        self._limit     = None

    def select(self, *columns):
        self._columns = list(columns) if columns else ["*"]
        return self

    def from_table(self, table):
        self._table = table
        return self

    def where(self, condition):
        self._wheres.append(condition)
        return self

    def order_by(self, column, desc=False):
        self._order_col  = column
        self._order_desc = desc
        return self

    def limit(self, n):
        self._limit = n
        return self

    def build(self):
        if not self._table:
            raise ValueError("Table name is required (call from_table())")
        cols  = ", ".join(self._columns)
        sql   = f"SELECT {cols} FROM {self._table}"
        if self._wheres:
            sql += " WHERE " + " AND ".join(self._wheres)
        if self._order_col:
            sql += f" ORDER BY {self._order_col}"
            if self._order_desc: sql += " DESC"
        if self._limit:
            sql += f" LIMIT {self._limit}"
        result = sql
        self._reset()
        return result


qb = QueryBuilder()

q1 = qb.from_table("users").where("age > 18").order_by("name").limit(10).build()
q2 = qb.select("name", "email").from_table("customers").where("country = 'IN'").where("active = 1").build()
q3 = qb.select("id", "amount").from_table("orders").where("status = 'pending'").order_by("amount", desc=True).build()

print(q1)
print(q2)
print(q3)
"""
