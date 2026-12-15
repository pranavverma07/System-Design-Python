# Day 34: Notification System — LLD

## Problem Statement

Design a notification service that other services call to reach users:

- Channels: **Email, SMS, Push** (more later: WhatsApp, Slack, in-app)
- Messages are built from **templates** with variables (`"Hi {name}, your order {order_id} shipped"`)
- Users have **preferences**: opt-outs per channel, quiet hours, a per-category choice ("marketing by email only")
- Some notifications are **critical** (OTP, security alert) and bypass preferences
- Providers fail: **retry with exponential backoff**, then send to a **dead letter queue**
- Never send the same notification twice (**idempotency**)
- Don't spam: **rate limit** per user per channel

---

## Step 1 — Requirements

**Functional**
1. `notify(user_id, template_id, data, category, priority, idempotency_key)`
2. Render a template per channel (email has subject + body, SMS is 160 chars)
3. Route to channels using user preferences + priority
4. Retry transient failures; dead-letter permanent ones
5. Track delivery status per channel

**Non-functional**
- At-least-once delivery, made effectively-once with idempotency keys
- Providers are swappable (SES → SendGrid) without touching business code
- High throughput: callers must not wait for slow providers (async via queue)

---

## Step 2 — Entities

| Concept | Class | Pattern |
|---------|-------|---------|
| Channel | `Channel` ABC → `EmailChannel`, `SmsChannel`, `PushChannel` | Strategy / polymorphism |
| Vendor | `EmailProvider` → `SesProvider`, `SendGridProvider` | Adapter |
| Template | `Template(id, per-channel text)` | — |
| Rendered message | `Message(channel, recipient, subject, body)` | Value object |
| Preferences | `UserPreferences` | — |
| Routing | `RoutingPolicy` | Strategy / Chain of rules |
| Reliability | `RetryingSender` | Decorator |
| Failure sink | `DeadLetterQueue` | — |
| Request | `NotificationRequest` | Command (queued) |
| Entry point | `NotificationService` | Facade |

---

## Step 3 — Channels: Open/Closed in action

```python
class Channel(ABC):
    name: str

    @abstractmethod
    def address_for(self, user) -> str | None: ...

    @abstractmethod
    def send(self, message) -> None: ...      # raises TransientError / PermanentError

class SmsChannel(Channel):
    name = "sms"
    def __init__(self, provider): self.provider = provider     # Twilio adapter, etc.
    def address_for(self, user): return user.phone
    def send(self, message):
        self.provider.send_sms(message.recipient, message.body[:160])
```

Adding WhatsApp = one new class + one registry entry. **No `if channel == "sms"` anywhere.**

---

## Step 4 — Routing with Preferences

Routing is a policy, not a pile of `if`s inside `notify()`:

```python
class RoutingPolicy:
    def channels_for(self, user, prefs, request, now) -> list[str]:
        if request.priority is Priority.CRITICAL:
            return [c for c in request.channels if self.registry[c].address_for(user)]
        chosen = []
        for c in request.channels:
            if c in prefs.opted_out:                       continue
            if request.category in prefs.blocked_categories: continue
            if prefs.in_quiet_hours(now) and c != "email": continue
            chosen.append(c)
        return chosen
```

Rule order matters; keeping it in one class makes it testable in isolation.

---

## Step 5 — Reliability: Retry with Backoff (Decorator)

Failures come in two kinds:

| Kind | Example | Action |
|------|---------|--------|
| **Transient** | timeout, 503, rate-limited by provider | retry after `base * 2**attempt` (+ jitter) |
| **Permanent** | invalid phone number, unsubscribed email | don't retry → dead letter |

```python
class RetryingSender:
    def __init__(self, inner, max_attempts=4, base_delay=0.5, sleep=time.sleep, dlq=None):
        ...
    def send(self, message):
        for attempt in range(self.max_attempts):
            try:
                return self.inner.send(message)
            except PermanentError as e:
                self.dlq.put(message, str(e)); raise
            except TransientError as e:
                if attempt == self.max_attempts - 1:
                    self.dlq.put(message, f"gave up: {e}"); raise
                self.sleep(self.base_delay * 2 ** attempt)
```

Because it *wraps* a channel and exposes the same `send()`, it composes with anything: `RetryingSender(RateLimitedSender(SmsChannel(twilio)))`.

**Jitter**: if 10,000 messages fail at once and all retry at exactly 0.5 s, 1 s, 2 s, you DDoS the recovering provider. Add `random.uniform(0, delay)`.

**Circuit breaker** (bonus): after N consecutive failures, stop calling the provider for a cool-down period and fail fast — or fail over to a secondary provider.

---

## Step 6 — Idempotency

Callers retry too (their HTTP call timed out, but we had actually accepted it). Store `idempotency_key → result` and return the stored result for repeats. Same idea as Day 29, applied per notification.

---

## HLD Sketch

```
Order Service ─┐
Auth Service  ─┼─► Notification API ─► validate, dedupe ─► Kafka topic per priority
Marketing     ─┘                                              │
                                          ┌───────────────────┼──────────────────┐
                                     Email workers        SMS workers        Push workers
                                          │                   │                  │
                                    SES / SendGrid        Twilio / SNS        APNs / FCM
                                          └────── status events ──► Status DB / analytics
                                                 failures ──► DLQ ──► alerting / replay
Preferences DB (cached) · Template store (versioned) · Rate limiter (Redis)
```

- **Separate queues per priority**: a 5M-user marketing blast must never delay an OTP.
- **Separate workers per channel**: SMS provider outage doesn't block email.
- **Templates are versioned** so in-flight messages render consistently.

---

## Patterns Used

| Pattern | Where |
|---------|-------|
| Strategy | Channels, routing policy |
| Adapter | Vendor SDKs behind provider interfaces |
| Decorator | Retry, rate limiting, logging around `send()` |
| Template Method | Base channel: render → validate → deliver |
| Observer | Delivery status events |
| Facade | `NotificationService.notify()` |
| Command | Queued `NotificationRequest` |

---

## Key Takeaways

- **Polymorphic channels** make new channels additive (OCP)
- **Routing is a policy object**, testable without sending anything
- **Classify errors** (transient vs permanent) — it decides retry vs dead-letter
- **Decorators** layer reliability without touching channel code
- **Inject `sleep` and `clock`** so retries are instant in tests
- **Priority queues + per-channel workers** isolate failures in production

---

## Exercises

```bash
cd Phase5_Advanced_LLD/Day34_Notification_System
python practice.py
```

1. **Templates & channels** — polymorphic channels and safe template rendering
2. **Preference routing** — opt-outs, categories, quiet hours, critical bypass
3. **RetryingSender** — exponential backoff with injected sleep, DLQ, idempotency

Full reference design: `solution.py`.

---

## Next Up
**Day 35: Ride Sharing (Uber/Lyft)** — trip lifecycle state machine, driver matching strategies, surge pricing.
