# P11 — Safe booking retries

The client generates one key per booking intent and sends it with each retry. The PostgreSQL reservation and successful response snapshot commit with the key claim in one transaction. A retry with the same payload replays the original result, including after a later cancellation. A different request with the same key gets 409. The duplicate request never schedules a second simulated email.

With a lost request, resending creates the reservation once. With a lost reply after commit, resending replays it. The test simulates the second case and checks one stored reservation and one email admission. The retry helper uses a per-attempt timeout, bounded attempts, and randomized exponential backoff for transport errors and selected gateway errors. It returns 4xx without retrying.

Apply db/011-idempotency.sql after db/009-exclusion.sql. The local test uses the in-memory adapter. A separate PostgreSQL 17.12 run verified that a new service instance replayed the original 201 after cancellation, rejected changed data on the same key, and stored exactly one reservation for that key.

[Course brief](https://teaching.ultimerinc.com/#/P11/welcome)
