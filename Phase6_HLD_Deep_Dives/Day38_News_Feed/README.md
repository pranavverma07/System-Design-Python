# Day 38: News Feed (Twitter / Instagram Home Timeline)

## Problem Statement

Users follow other users. The **home feed** shows the newest posts from everyone you follow.

- Post: ~5K writes/s. Feed reads: ~500K/s (**read-heavy, about 100:1**)
- Most users follow a few hundred accounts; **celebrities** have tens of millions of followers
- Feed load latency < 200 ms; new posts should appear within seconds (eventual consistency is fine)

---

## The Core Question: when do you build the feed?

### Fan-out on READ (pull)

```
GET /feed → for each followee: fetch their recent posts → merge by time → top K
```
- ✅ Posting is O(1); no wasted work for inactive users; celebrities are no problem
- ❌ Reading is slow: hundreds of queries + a merge **on every page view**

### Fan-out on WRITE (push)

```
POST → for each follower: prepend post_id to follower's cached feed (Redis list, capped at ~800)
GET /feed → read one precomputed list
```
- ✅ Reads are a single cache lookup
- ❌ A celebrity post = **millions of writes**; work is wasted on inactive users

### Hybrid (what Twitter/Instagram actually do)

- Normal authors: **push** to followers' feeds
- Celebrities (followers > threshold): **don't push**; at read time **pull** their recent posts and merge them into the precomputed feed
- Inactive users: skip push; rebuild their feed lazily on their next login

```
feed(user) = merge( precomputed_feed[user],                 # pushed
                    recent_posts(c) for c in celebrities user follows )   # pulled
```

---

## Merging K sorted lists: the heap

Each followee's posts are already sorted newest-first. Merging K lists to get the top N is a classic **heap** problem: O(N log K), not "concatenate everything and sort".

```python
import heapq, itertools

def merge_newest(timelines, limit):
    # each timeline: list of (timestamp, post_id), newest first
    merged = heapq.merge(*timelines, key=lambda p: p[0], reverse=True)
    return list(itertools.islice(merged, limit))
```

`heapq.merge` is lazy: it only pulls as many items as you consume.

---

## Pagination: cursors, not offsets

`?page=3` breaks when new posts arrive (items shift and you see duplicates). Use a **cursor**: "give me 20 posts older than (timestamp, post_id) X". Ties on timestamp are broken by id.

---

## Data model

| Store | Content | Tech |
|-------|---------|------|
| Posts | post_id, author, text, media refs, created_at | sharded by post_id (Snowflake ids are time-sortable) |
| Social graph | follower ↔ followee | sharded by user, both directions |
| Feed cache | user_id → list of post_ids (capped) | Redis lists |
| Media | images/video | object storage + CDN |

Store **ids** in the feed cache, not full posts: then edits and deletes only change one place ("hydrate" ids into posts at read time, from a post cache).

---

## Architecture

```
POST /posts ─► Post Service ─► Posts DB
                    └─► Kafka "post_created" ─► Fan-out workers ─► Feed cache (Redis)
                                                     │ (skip if author is a celebrity)
GET /feed ─► Feed Service ─► feed cache  +  pull celebrity posts ─► merge ─► hydrate ─► rank?
```

Ranking (ML models for relevance instead of pure recency) sits on top of the same candidate-generation pipeline.

---

## Key Takeaways

- **Push** optimises reads, **pull** optimises writes; **hybrid** handles the celebrity skew
- Merge sorted timelines with a **heap**: O(N log K)
- **Cursor pagination** stays stable while new items arrive
- Cache **ids**, hydrate later; cap the feed length

---

## Exercises

```bash
cd Phase6_HLD_Deep_Dives/Day38_News_Feed
python practice.py
```

1. **Fan-out on write**: a push-based feed with caps and cost counting
2. **Fan-out on read**: heap merging with cursor pagination
3. **Hybrid**: push for normal users, pull for celebrities, merged with no duplicates

---

## Next Up
**Day 39: Chat System** — message ordering, presence, offline delivery and group fan-out.
