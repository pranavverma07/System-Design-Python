# Day 14: Structural Patterns

## Learning Objectives
By end of today you will:
- Implement the Adapter, Decorator, and Facade patterns
- Know when each structural pattern applies
- Understand how they differ from each other
- See real-world applications in system design

---

## Structural Patterns Overview

Structural patterns are about **composing classes and objects** to form larger structures.

| Pattern | Intent | Analogy |
|---------|--------|---------|
| **Adapter** | Make incompatible interfaces work together | Power plug adapter |
| **Decorator** | Add behavior dynamically without subclassing | Coffee with milk/sugar add-ons |
| **Facade** | Provide a simple interface to a complex subsystem | TV remote hides complex electronics |

---

## 1. Adapter Pattern

**Intent:** Convert one interface to another so incompatible classes can work together.

**When:** You're integrating a third-party library or legacy system that has a different API than you expect.

```python
# Existing interface your code expects
class JSONDataProcessor:
    def load_json(self, json_string):
        import json
        return json.loads(json_string)

    def process(self, data: dict):
        print(f"Processing JSON data: {data}")


# Third-party XML library you need to use (different interface)
class XMLParser:
    """Legacy/third-party XML parser — API we cannot change."""
    def parse_xml(self, xml_string):
        # simulated parsing
        return {"from_xml": xml_string, "parsed": True}

    def get_element(self, parsed, key):
        return parsed.get(key)


# PROBLEM: Your system calls process(dict) but XMLParser returns differently
# SOLUTION: Adapter wraps XMLParser to match your expected interface

class XMLToJSONAdapter:
    """Adapts XMLParser to work where a JSON processor is expected."""

    def __init__(self, xml_parser: XMLParser):
        self._parser = xml_parser

    def load_json(self, xml_string):
        """Converts XML string to dict (same interface as JSONDataProcessor)."""
        parsed = self._parser.parse_xml(xml_string)
        return {"data": parsed.get("from_xml"), "source": "xml"}

    def process(self, data: dict):
        print(f"Processing (via XML adapter): {data}")


# Client code — works with EITHER processor transparently
def run_pipeline(processor, raw_data):
    data = processor.load_json(raw_data)
    processor.process(data)


json_proc = JSONDataProcessor()
xml_proc  = XMLToJSONAdapter(XMLParser())

run_pipeline(json_proc, '{"name": "Alice", "age": 30}')
run_pipeline(xml_proc,  '<user><name>Bob</name></user>')
```

### Adapter for Payment Gateway Migration

```python
class LegacyPaymentGateway:
    """Old system we can't change."""
    def make_payment(self, amount_cents, card_num):
        print(f"Legacy: charging {amount_cents} cents on card {card_num[-4:]}")
        return 0   # 0 = success

class ModernPaymentInterface:
    def charge(self, amount_dollars: float, card: dict) -> dict:
        raise NotImplementedError

class LegacyGatewayAdapter(ModernPaymentInterface):
    def __init__(self):
        self._legacy = LegacyPaymentGateway()

    def charge(self, amount_dollars, card):
        amount_cents = int(amount_dollars * 100)
        result_code  = self._legacy.make_payment(amount_cents, card["number"])
        return {"success": result_code == 0, "amount": amount_dollars}


adapter = LegacyGatewayAdapter()
result  = adapter.charge(99.99, {"number": "1234567890123456"})
print(result)
```

---

## 2. Decorator Pattern

**Intent:** Dynamically add behavior to an object **without subclassing**.

**When:** You want to add optional features that can be combined in any order (logging, caching, validation, auth).

```python
# Note: this is the design pattern Decorator, not Python's @decorator syntax
# (though Python decorators implement this pattern for functions)

from abc import ABC, abstractmethod


class Coffee(ABC):
    @abstractmethod
    def cost(self) -> float: pass

    @abstractmethod
    def description(self) -> str: pass


class SimpleCoffee(Coffee):
    def cost(self): return 1.00
    def description(self): return "Simple coffee"


class CoffeeDecorator(Coffee, ABC):
    def __init__(self, coffee: Coffee):
        self._coffee = coffee

    def cost(self): return self._coffee.cost()
    def description(self): return self._coffee.description()


class Milk(CoffeeDecorator):
    def cost(self): return self._coffee.cost() + 0.25
    def description(self): return self._coffee.description() + ", milk"


class Sugar(CoffeeDecorator):
    def cost(self): return self._coffee.cost() + 0.10
    def description(self): return self._coffee.description() + ", sugar"


class WhipCream(CoffeeDecorator):
    def cost(self): return self._coffee.cost() + 0.50
    def description(self): return self._coffee.description() + ", whip cream"


class ExtraShot(CoffeeDecorator):
    def cost(self): return self._coffee.cost() + 0.75
    def description(self): return self._coffee.description() + ", extra shot"


# Build any combination dynamically
c1 = SimpleCoffee()
c2 = Milk(Sugar(SimpleCoffee()))
c3 = WhipCream(Milk(ExtraShot(Milk(SimpleCoffee()))))

for c in [c1, c2, c3]:
    print(f"${c.cost():.2f} — {c.description()}")
```

### Decorator for Logging/Auth/Caching (more practical):

```python
class DataService:
    def get_user(self, user_id):
        print(f"DB: fetching user {user_id}")
        return {"id": user_id, "name": "Alice"}


class LoggingDecorator:
    def __init__(self, service):
        self._service = service

    def get_user(self, user_id):
        print(f"[LOG] get_user called with id={user_id}")
        result = self._service.get_user(user_id)
        print(f"[LOG] get_user returned: {result}")
        return result


class CachingDecorator:
    def __init__(self, service):
        self._service = service
        self._cache   = {}

    def get_user(self, user_id):
        if user_id in self._cache:
            print(f"[CACHE] Returning cached user {user_id}")
            return self._cache[user_id]
        result = self._service.get_user(user_id)
        self._cache[user_id] = result
        return result


# Stack decorators: Caching → Logging → DataService
service = CachingDecorator(LoggingDecorator(DataService()))

service.get_user(1)   # DB fetch + log
service.get_user(1)   # cache hit — no DB, no log
service.get_user(2)   # DB fetch + log
```

---

## 3. Facade Pattern

**Intent:** Provide a **simple interface** to a complex subsystem.

**When:** Your system has many interconnected classes that clients shouldn't need to understand.

```python
# Complex subsystem — many classes, many steps
class VideoFile:
    def __init__(self, filename):
        self.filename = filename
        print(f"VideoFile: opening {filename}")

class AudioMixer:
    def fix_audio(self, video):
        print(f"AudioMixer: fixing audio in {video.filename}")

class VideoDecoder:
    def decode(self, video, codec):
        print(f"VideoDecoder: decoding {video.filename} with {codec}")

class BitrateReader:
    def read(self, video):
        print(f"BitrateReader: reading bitrate of {video.filename}")
        return 1080

class VideoEncoder:
    def encode(self, video, output_format):
        print(f"VideoEncoder: encoding {video.filename} to {output_format}")
        return f"{video.filename.split('.')[0]}.{output_format}"


# FACADE: hides all the complexity
class VideoConverter:
    """Simple interface to the complex video conversion subsystem."""

    def __init__(self):
        self._decoder  = VideoDecoder()
        self._mixer    = AudioMixer()
        self._reader   = BitrateReader()
        self._encoder  = VideoEncoder()

    def convert(self, filename, output_format):
        print(f"\n--- Converting {filename} to {output_format} ---")
        video   = VideoFile(filename)
        codec   = "h264" if output_format == "mp4" else "vp9"
        self._decoder.decode(video, codec)
        self._mixer.fix_audio(video)
        bitrate = self._reader.read(video)
        result  = self._encoder.encode(video, output_format)
        print(f"Done! Output: {result}")
        return result


# Client uses only the facade — clean and simple
converter = VideoConverter()
converter.convert("lecture.avi", "mp4")
converter.convert("movie.mkv", "webm")
```

---

## Pattern Differences

```
Adapter:    COMPATIBILITY — "I need X interface but only have Y"
Decorator:  EXTENSION     — "I want to add features to this object"
Facade:     SIMPLIFICATION — "This subsystem is complex; give me one entry point"
```

---

## Key Takeaways

1. **Adapter** — wraps one interface to match another; use when integrating incompatible APIs
2. **Decorator** — wraps an object to add behavior; stackable; avoids class explosion from subclassing
3. **Facade** — wraps an entire subsystem; simplifies usage for clients

---

## Exercises

See `exercises.py` for today's practice problems.

---

## Guided Practice (locked, one at a time)

Three progressive exercises for this day: warm-up, core, stretch. Each has a story, design questions to think about first, and hints revealed one by one. The next one unlocks only when your solution passes the checks.

```bash
cd Phase2_Advanced_Python/Day14_Structural_Patterns
python practice.py          # unlock / show the current exercise
python practice.py hint     # one hint at a time
python practice.py check    # run the checks
```

---

## Next Up
**Day 15: Behavioral Patterns** — Observer, Strategy, and Command — patterns for how objects communicate and delegate responsibilities.
