"""
Day 14 Exercises: Structural Patterns (Adapter, Decorator, Facade)
===================================================================
"""

from abc import ABC, abstractmethod


# =============================================================================
# Exercise 1: Adapter — Legacy Database (Easy)
# =============================================================================
# You have a modern interface your code uses:
#   class ModernDB:
#     connect(host, port, db_name) -> bool
#     execute(query) -> list[dict]
#     close() -> None
#
# But you're given a legacy system with:
#   class OldDatabase:
#     open_connection(connection_string) -> None    # "host:port/db"
#     run_sql(sql_text) -> list                    # returns list of tuples
#     disconnect() -> None
#
# Write an `OldDatabaseAdapter` that makes OldDatabase work like ModernDB.
# The adapter should convert:
#   - host/port/name → connection string
#   - list of tuples → list of dicts (use column names from SQL SELECT clause)
#
# Test: use adapter with code that expects ModernDB.

# --- Your code here ---

class OldDatabase:
    """Legacy system — DO NOT MODIFY."""
    def open_connection(self, connection_string):
        print(f"OldDB: opening {connection_string}")
        self._connected = True

    def run_sql(self, sql_text):
        print(f"OldDB: executing '{sql_text}'")
        if "users" in sql_text:
            return [(1, "Alice", "alice@x.com"), (2, "Bob", "bob@x.com")]
        return []

    def disconnect(self):
        print("OldDB: disconnecting")
        self._connected = False

# Write OldDatabaseAdapter here:


# =============================================================================
# Exercise 2: Decorator — Text Formatter (Medium)
# =============================================================================
# Build a text formatting system using the Decorator pattern:
#
# TextComponent(ABC)
#   render(self) -> str
#
# PlainText(TextComponent)
#   __init__(self, text)
#   render(self) -> text unchanged
#
# TextDecorator(TextComponent, ABC)
#   __init__(self, component: TextComponent)
#   render(self) → delegates to wrapped component (add behavior around it)
#
# Concrete Decorators:
#   Bold(TextDecorator)    → wraps text in ** (markdown bold): **text**
#   Italic(TextDecorator)  → wraps in _: _text_
#   Underline(TextDecorator) → wraps in __: __text__
#   Uppercase(TextDecorator) → converts to uppercase
#   Trim(TextDecorator)    → strips whitespace from text
#   Quote(TextDecorator)   → wraps in "quotes"
#
# Test:
#   Plain "hello world"
#   Bold(Italic(PlainText("hello world")))
#   Uppercase(Bold(Trim(PlainText("  hello world  "))))
#   Build a text that uses ALL decorators stacked.

# --- Your code here ---


# =============================================================================
# Exercise 3: Facade — Home Theater System (Medium)
# =============================================================================
# You have these complex subsystem classes (don't simplify them):

class TV:
    def turn_on(self): print("TV: powered on")
    def turn_off(self): print("TV: powered off")
    def set_input(self, source): print(f"TV: input set to {source}")
    def set_volume(self, level): print(f"TV: volume = {level}")

class SoundSystem:
    def turn_on(self): print("Sound: powered on")
    def turn_off(self): print("Sound: powered off")
    def set_mode(self, mode): print(f"Sound: mode = {mode}")  # "stereo", "surround"
    def set_volume(self, level): print(f"Sound: volume = {level}")

class StreamingPlayer:
    def turn_on(self): print("Player: powered on")
    def turn_off(self): print("Player: powered off")
    def connect_to(self, service): print(f"Player: connected to {service}")
    def play(self, title): print(f"Player: playing '{title}'")
    def pause(self): print("Player: paused")

class SmartLights:
    def dim(self, level): print(f"Lights: dimmed to {level}%")
    def full_brightness(self): print("Lights: full brightness")
    def movie_mode(self): print("Lights: movie mode (10%)")

# Write a `HomeTheaterFacade` with these simple methods:
#   watch_movie(self, title, service="Netflix")
#     → turns everything on, connects to service, dims lights, plays movie
#   end_movie(self)
#     → stops everything, turns lights back on
#   quick_watch(self, title)
#     → simple version with defaults
#
# Client should only interact with HomeTheaterFacade.

# --- Your code here ---


# =============================================================================
# Exercise 4: All Three Patterns (Hard)
# =============================================================================
# Build a data export system using all three patterns:
#
# 1. ADAPTER: You receive data from two sources with different APIs.
#    Create adapters so both work with a unified DataSource interface:
#      DataSource(ABC): read() -> list[dict]
#
#    class CSVReader (old system):
#      load_file(path) -> str (returns CSV text)
#      parse(csv_text) -> list[list]  (list of rows as lists)
#
#    class APIClient (external API):
#      fetch(endpoint, api_key) -> dict with "results" key
#
#    Build: CSVAdapter, APIAdapter — both implement DataSource
#
# 2. DECORATOR: Add processing steps to a DataSource:
#    FilterDecorator(predicate) — filters records
#    TransformDecorator(transform_fn) — applies fn to each record
#    LimitDecorator(n) — returns first n records
#
# 3. FACADE: ExportPipeline
#    __init__(self, source, output_format)
#    run(self) → reads data, processes, formats, prints result count
#    Internally handles: reading, formatting (JSON/CSV/table), writing
#
# Put it all together: APIAdapter → FilterDecorator → LimitDecorator → ExportPipeline

# --- Your code here ---


# =============================================================================
# SOLUTIONS
# =============================================================================

"""
# ---- Solution 1 ----

class OldDatabaseAdapter:
    def __init__(self, old_db: OldDatabase):
        self._db = old_db

    def connect(self, host, port, db_name):
        conn_str = f"{host}:{port}/{db_name}"
        try:
            self._db.open_connection(conn_str)
            return True
        except Exception:
            return False

    def execute(self, query):
        rows = self._db.run_sql(query)
        # Extract column names from SELECT ... FROM query
        try:
            select_part = query.upper().split("FROM")[0].replace("SELECT", "").strip()
            if select_part == "*":
                columns = ["id", "name", "email"]  # default for *
            else:
                columns = [c.strip().lower() for c in select_part.split(",")]
        except Exception:
            columns = [f"col{i}" for i in range(len(rows[0]) if rows else 0)]
        return [dict(zip(columns, row)) for row in rows]

    def close(self):
        self._db.disconnect()


def use_modern_db(db):
    db.connect("localhost", 5432, "app_db")
    results = db.execute("SELECT * FROM users")
    print(f"Results: {results}")
    db.close()

use_modern_db(OldDatabaseAdapter(OldDatabase()))
"""

"""
# ---- Solution 2 ----

class TextComponent(ABC):
    @abstractmethod
    def render(self): pass

class PlainText(TextComponent):
    def __init__(self, text): self._text = text
    def render(self): return self._text

class TextDecorator(TextComponent, ABC):
    def __init__(self, component):
        self._component = component
    def render(self): return self._component.render()

class Bold(TextDecorator):
    def render(self): return f"**{self._component.render()}**"

class Italic(TextDecorator):
    def render(self): return f"_{self._component.render()}_"

class Underline(TextDecorator):
    def render(self): return f"__{self._component.render()}__"

class Uppercase(TextDecorator):
    def render(self): return self._component.render().upper()

class Trim(TextDecorator):
    def render(self): return self._component.render().strip()

class Quote(TextDecorator):
    def render(self): return f'"{self._component.render()}"'


t1 = PlainText("hello world")
t2 = Bold(Italic(PlainText("hello world")))
t3 = Uppercase(Bold(Trim(PlainText("  hello world  "))))
t4 = Quote(Bold(Italic(Uppercase(Trim(PlainText("  python  "))))))

for t in [t1, t2, t3, t4]:
    print(t.render())
"""

"""
# ---- Solution 3 ----

class HomeTheaterFacade:
    def __init__(self):
        self._tv      = TV()
        self._sound   = SoundSystem()
        self._player  = StreamingPlayer()
        self._lights  = SmartLights()

    def watch_movie(self, title, service="Netflix"):
        print("\\n--- Preparing movie night ---")
        self._lights.movie_mode()
        self._sound.turn_on()
        self._sound.set_mode("surround")
        self._sound.set_volume(30)
        self._tv.turn_on()
        self._tv.set_input("HDMI")
        self._player.turn_on()
        self._player.connect_to(service)
        self._player.play(title)
        print(f"--- Enjoy '{title}'! ---\\n")

    def end_movie(self):
        print("\\n--- Ending movie ---")
        self._player.pause()
        self._player.turn_off()
        self._tv.turn_off()
        self._sound.turn_off()
        self._lights.full_brightness()
        print("--- Goodbye! ---\\n")

    def quick_watch(self, title):
        self.watch_movie(title)


theater = HomeTheaterFacade()
theater.watch_movie("Inception", "Netflix")
theater.end_movie()
"""
