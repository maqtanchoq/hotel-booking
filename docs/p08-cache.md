# P08 — Cache-aside availability

Run the server with REDIS_URL and DATABASE_URL. Compare median and p95 latency for repeated GET /rooms requests with Redis disabled and enabled, using identical dates and load. Cache keys include both dates and a generation. Successful mutations increment the generation, so a concurrent calculation for an older generation cannot refill a readable key. Old results expire after 30 seconds. Redis connection failures fall back to the booking store.

The deterministic test uses an in-memory Redis substitute. It shows a stale search after a write bypasses invalidation. A stale search never grants a booking. The store validates availability. A successful mutation through the configured service makes the next search see fresh data. A generation update that fails during a Redis outage leaves a bounded stale window after Redis returns.

[Course brief](https://teaching.ultimerinc.com/#/P08/welcome)

Run python -m labs.p08_cache_latency against the lab services for 50 samples per mode. The Windows Redis process could not start in this environment, so the measured Redis median and p95 are pending.
