"""
Day 34: Notification System — reference design

Run:  python solution.py

  * Channel strategy (email / sms / push) behind one interface
  * Templates rendered per channel, with missing-variable detection
  * RoutingPolicy: opt-outs, blocked categories, quiet hours, critical bypass
  * RetryingSender decorator: exponential backoff + jitter hook, DLQ
  * NotificationService facade with idempotency keys
"""
import string
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum


# ---------------------------------------------------------------- errors ---
class TransientError(Exception):
    """Worth retrying: timeouts, 5xx, provider throttling."""


class PermanentError(Exception):
    """Never retry: bad address, unsubscribed, invalid payload."""


class TemplateError(Exception):
    pass


# ------------------------------------------------------------ value types --
class Priority(Enum):
    LOW = 1
    NORMAL = 2
    CRITICAL = 3


@dataclass(frozen=True)
class User:
    user_id: str
    name: str
    email: str = None
    phone: str = None
    device_token: str = None


@dataclass(frozen=True)
class Message:
    channel: str
    recipient: str
    subject: str
    body: str


@dataclass
class UserPreferences:
    opted_out: set = field(default_factory=set)            # channel names
    blocked_categories: set = field(default_factory=set)   # e.g. {"marketing"}
    quiet_hours: tuple = None                              # (22, 7) -> 22:00..06:59

    def in_quiet_hours(self, hour):
        if not self.quiet_hours:
            return False
        start, end = self.quiet_hours
        return start <= hour or hour < end if start > end else start <= hour < end


# ------------------------------------------------------------- templates ---
class Template:
    def __init__(self, template_id, subject="", **bodies):
        """bodies per channel: Template("shipped", subject="...", email="...", sms="...")"""
        self.template_id = template_id
        self.subject = subject
        self.bodies = bodies

    @staticmethod
    def _fields(text):
        return {name for _, name, _, _ in string.Formatter().parse(text) if name}

    def render(self, channel, data):
        if channel not in self.bodies:
            raise TemplateError(f"{self.template_id} has no {channel} body")
        body = self.bodies[channel]
        missing = (self._fields(body) | self._fields(self.subject)) - set(data)
        if missing:
            raise TemplateError(f"missing variables: {sorted(missing)}")
        return self.subject.format(**data), body.format(**data)


# --------------------------------------------------------------- channels --
class Channel(ABC):
    name = None

    @abstractmethod
    def address_for(self, user):
        ...

    @abstractmethod
    def send(self, message):
        ...


class RecordingChannel(Channel):
    """Base for the demo channels: records what was 'delivered'."""
    def __init__(self):
        self.sent = []

    def send(self, message):
        self.sent.append(message)


class EmailChannel(RecordingChannel):
    name = "email"

    def address_for(self, user):
        return user.email


class SmsChannel(RecordingChannel):
    name = "sms"
    LIMIT = 160

    def address_for(self, user):
        return user.phone

    def send(self, message):
        if not message.recipient.startswith("+"):
            raise PermanentError(f"invalid phone {message.recipient}")
        super().send(Message(message.channel, message.recipient, "", message.body[: self.LIMIT]))


class PushChannel(RecordingChannel):
    name = "push"

    def address_for(self, user):
        return user.device_token


# ---------------------------------------------------------------- routing --
class RoutingPolicy:
    def channels_for(self, user, prefs, requested, category, priority, hour, registry):
        reachable = [c for c in requested if c in registry and registry[c].address_for(user)]
        if priority is Priority.CRITICAL:
            return reachable
        if category in prefs.blocked_categories:
            return []
        out = [c for c in reachable if c not in prefs.opted_out]
        if prefs.in_quiet_hours(hour):
            out = [c for c in out if c == "email"]       # email is silent; buzzing is not
        return out


# ------------------------------------------------------------ reliability --
class DeadLetterQueue:
    def __init__(self):
        self.items = []

    def put(self, message, reason):
        self.items.append((message, reason))


class RetryingSender:
    """Decorator: same send() interface as a Channel."""
    def __init__(self, inner, dlq, max_attempts=4, base_delay=0.5, sleep=None, jitter=None):
        self.inner = inner
        self.dlq = dlq
        self.max_attempts = max_attempts
        self.base_delay = base_delay
        self.sleep = sleep or __import__("time").sleep
        self.jitter = jitter or (lambda delay: delay)     # e.g. random.uniform(0, delay)

    @property
    def name(self):
        return self.inner.name

    def address_for(self, user):
        return self.inner.address_for(user)

    def send(self, message):
        for attempt in range(self.max_attempts):
            try:
                return self.inner.send(message)
            except PermanentError as e:
                self.dlq.put(message, f"permanent: {e}")
                raise
            except TransientError as e:
                if attempt == self.max_attempts - 1:
                    self.dlq.put(message, f"gave up after {self.max_attempts}: {e}")
                    raise
                self.sleep(self.jitter(self.base_delay * 2 ** attempt))


# ----------------------------------------------------------------- facade --
class NotificationService:
    def __init__(self, users, prefs, templates, channels, routing=None, hour=lambda: 12):
        self.users = users
        self.prefs = prefs
        self.templates = templates
        self.channels = {c.name: c for c in channels}
        self.routing = routing or RoutingPolicy()
        self.hour = hour
        self._results = {}                 # idempotency_key -> result

    def notify(self, user_id, template_id, data, channels=("email", "sms", "push"),
               category="transactional", priority=Priority.NORMAL, idempotency_key=None):
        if idempotency_key and idempotency_key in self._results:
            return self._results[idempotency_key]

        user = self.users[user_id]
        prefs = self.prefs.get(user_id, UserPreferences())
        template = self.templates[template_id]
        chosen = self.routing.channels_for(user, prefs, channels, category, priority,
                                           self.hour(), self.channels)
        result = {}
        for name in chosen:
            channel = self.channels[name]
            try:
                subject, body = template.render(name, {"name": user.name, **data})
                channel.send(Message(name, channel.address_for(user), subject, body))
                result[name] = "sent"
            except (TransientError, PermanentError, TemplateError) as e:
                result[name] = f"failed: {e}"
        if idempotency_key:
            self._results[idempotency_key] = result
        return result


# ------------------------------------------------------------------- demo --
if __name__ == "__main__":
    class FlakyEmail(EmailChannel):
        def __init__(self, failures):
            super().__init__()
            self.failures = failures

        def send(self, message):
            if self.failures:
                self.failures -= 1
                raise TransientError("503 from provider")
            super().send(message)

    dlq, sleeps = DeadLetterQueue(), []
    email = FlakyEmail(failures=2)
    sms, push = SmsChannel(), PushChannel()
    service = NotificationService(
        users={"u1": User("u1", "Asha", "asha@example.com", "+15550100", "tok-1"),
               "u2": User("u2", "Ben", "ben@example.com", "5550199")},
        prefs={"u1": UserPreferences(opted_out={"push"}, quiet_hours=(22, 7))},
        templates={"shipped": Template("shipped", subject="Order {order_id} shipped",
                                       email="Hi {name}, order {order_id} is on its way.",
                                       sms="{name}: order {order_id} shipped",
                                       push="Order {order_id} shipped"),
                   "otp": Template("otp", sms="Your code is {code}", push="Code {code}")},
        channels=[RetryingSender(email, dlq, sleep=sleeps.append),
                  RetryingSender(sms, dlq, sleep=sleeps.append), push],
        hour=lambda: 23,
    )

    print(service.notify("u1", "shipped", {"order_id": 42}, idempotency_key="ship-42"))
    print("backoff sleeps:", sleeps)
    print(service.notify("u1", "shipped", {"order_id": 42}, idempotency_key="ship-42"), "(deduped)")
    print(service.notify("u1", "otp", {"code": 913}, channels=("sms", "push"),
                         priority=Priority.CRITICAL))
    print(service.notify("u2", "otp", {"code": 111}, channels=("sms",)))
    print("DLQ:", [(m.recipient, r) for m, r in dlq.items])
