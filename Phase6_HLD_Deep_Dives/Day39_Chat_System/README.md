# Day 39: Chat System (WhatsApp / Messenger / Slack)

## Problem Statement

- 1:1 and group chats (groups up to ~500 members)
- Messages are delivered in real time when the recipient is online, and **stored and delivered later** when offline
- Messages appear **in the same order for everyone** in a conversation
- Delivery receipts: sent ✓, delivered ✓✓, read (blue)
- **Presence**: online / last seen
- Multiple devices per user, each syncing its own history

Scale: 500M daily users, ~50 messages per user per day → ~300K messages/s at peak.

---

## Part 1 — Connections

HTTP request/response can't push messages to the client. Options:

| Technique | How | Verdict |
|-----------|-----|---------|
| Short polling | Ask every few seconds | wasteful, laggy |
| Long polling | Request hangs until there is data | OK fallback |
| **WebSocket** | One persistent bidirectional connection | ✅ standard |

Users connect to **chat servers** (stateful: they hold sockets). A **session registry** (Redis: `user/device → chat server`) tells the system which server a recipient is connected to.

```
Alice ══ws══ ChatServer 3 ──► registry: where is Bob? → ChatServer 7 ══ws══ Bob
                          └─► message store (persist FIRST, then deliver)
```

---

## Part 2 — Ordering

Wall-clock timestamps from devices are unreliable (skew, wrong clocks). Instead:

- The server assigns a **per-conversation sequence number** (1, 2, 3, …) when it persists a message. One conversation's sequence is owned by one partition/shard, so it's a simple counter.
- Clients display messages by sequence and detect **gaps**: if seq 7 arrives before 6, buffer 7 until 6 arrives (or fetch 6).
- Clients send a **client message id** (UUID) so a retried send isn't stored twice (idempotency).

Global ordering across all conversations is unnecessary and expensive. **Order only within a conversation.**

---

## Part 3 — Delivery and offline sync

Each device remembers the **last sequence it has seen** per conversation (a cursor). On reconnect:

```
client: "conversation 42, I have up to seq 118"
server: sends 119…N, then live messages
```

This one mechanism covers offline delivery, multiple devices, and recovery after a dropped connection. Receipts are just more cursors: `delivered_up_to`, `read_up_to` per member.

### Group fan-out
- Small groups: on send, look up members and deliver to each online device; offline members sync later.
- Huge channels (Slack/Discord): fan-out on read, like celebrity posts in Day 38.

---

## Part 4 — Presence

Online status is a **heartbeat** problem:

- Client sends a heartbeat every ~30 s; the server stores `last_seen[user] = now`
- `online = now - last_seen < timeout` (e.g. 60 s). Don't mark someone offline on one missed beat (flaky mobile networks).
- Publish presence **changes** only to users who care (contacts currently online), and batch them. Presence for a 500-member group is not broadcast on every flicker.

---

## Storage

| Data | Store |
|------|-------|
| Messages | Wide-column store partitioned by conversation_id, clustered by seq (Cassandra/HBase/ScyllaDB). Discord famously moved from MongoDB to Cassandra to ScyllaDB |
| Conversations, members | Relational DB |
| Session registry, presence | Redis (TTL keys) |
| Media | Object storage + CDN; messages only carry URLs |

End-to-end encryption (Signal protocol) means the server stores ciphertext and can't read, search or rank messages. This is a big product and architecture decision.

---

## Key Takeaways

- WebSockets + a **session registry** route messages to the right server
- **Per-conversation sequence numbers** give a total order where it matters; client message ids make sends idempotent
- **Cursors** (last seen seq) unify offline delivery, multi-device sync and receipts
- Presence = heartbeats + timeout, with change-only, interest-based fan-out

---

## Exercises

```bash
cd Phase6_HLD_Deep_Dives/Day39_Chat_System
python practice.py
```

1. **Sequencer + reorder buffer**: server-side ordering, idempotent sends, client gap handling
2. **Presence** with heartbeats, timeouts and change notifications
3. **Chat service**: groups, online delivery, offline sync with cursors, read receipts

---

## Next Up
**Day 40: Payment System (Capstone)**: double-entry ledger, idempotent payment state machine, reconciliation.
