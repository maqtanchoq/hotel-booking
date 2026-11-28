# P09 — Prevent double booking

Without coordination, A and B can both read R7 as free, then insert two overlapping reservations with distinct IDs. The availability lookup is advisory. The durable insert must enforce the invariant.

| Approach | Coordination and trade-off |
| --- | --- |
| Process lock | Serializes local writes. Each process has its own lock. |
| SELECT FOR UPDATE | Locks a stable room row before checking dates in the same transaction. Locking existing reservations misses an empty room. |
| Optimistic version | Compare-and-swap an inventory version for the room in the transaction and retry when it changed. Contention can cause repeated attempts. |
| Exclusion constraint | PostgreSQL enforces equal room and intersecting half-open ranges for confirmed rows across all writers. It rejects a competing insert and permits same-day checkout/check-in. |

Apply db/009-exclusion.sql after db/schema.sql on a database with no existing clashes. The API maps named exclusion violations to 409. Two simultaneous dispatches with the in-memory store pass the process-lock test. The migration requires btree_gist. On PostgreSQL 17.12, two separate service instances returned 201 and 409 with exactly one persisted reservation. The adapter takes a transaction-scoped room lock before inserting so concurrent GiST exclusion checks do not deadlock. The exclusion constraint still protects the data independently of the adapter.

[Course brief](https://teaching.ultimerinc.com/#/P09/welcome)

Run the isolated comparison with python -m labs.p09_strategies against a disposable PostgreSQL database. In the observed run, the unprotected case stored two rows. Each of the four protected approaches stored one. The optimistic run reported a version conflict for the second request.
