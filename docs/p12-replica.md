# P12 — Replica reads and read-your-writes

Run docker compose up -d. The primary is on 5432, the read-only standby on 5433, and Redis on 6379. Use DATABASE_URL and REPLICA_DATABASE_URL with the hotel database and local lab credentials from compose.yaml. Apply the migrations manually if using an existing primary volume.

Run this query on the primary after a burst of reservations and again after catch-up:

    SELECT application_name, state, replay_lag,
           pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) AS bytes_behind
    FROM pg_stat_replication;

A missing replication row differs from zero bytes behind. replay_lag can be null during idle periods. The physical slot retains WAL while the standby is disconnected, so monitor retained WAL.

The application routes recent booking and cancellation lookups to the primary by reservation ID for five seconds. It otherwise prefers the replica and falls back on a missing row or connection error. A replica delayed beyond five seconds can show an old status. Pins are process-local. The test models stale, pinned and caught-up reads. A native PostgreSQL 17.12 streaming test paused replay and measured 16,808 WAL bytes behind. The routed read saw the committed primary row while the standby lacked it. After replay resumed the standby caught up to 0 bytes and returned the same row. The native test seeded the standby from an offline copy. Docker Compose itself was not executed.

[Course brief](https://teaching.ultimerinc.com/#/P12/welcome)
