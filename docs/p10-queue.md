# P10 — Bounded confirmation queue

One worker thread runs a simulated I/O-bound email step. The request returns after the booking is stored and the enqueue is attempted. A full queue increments a rejection counter; the caller's booking remains confirmed. Shutdown stops admissions and waits for the accepted work. A process crash can still lose in-memory work. A durable outbox would change that guarantee.

If 40 bookings arrive per second and simulated delivery takes 50 ms, one worker can process about 20/s. An unbounded queue grows by about 20 jobs per second under sustained overload. A 32-item queue bounds the backlog and exposes overload as counted rejections.

Run the latency lab with python -m labs.p10_email_latency. The queue test blocks the worker deliberately, fills its only pending slot, verifies a rejection, and checks both admitted messages are delivered in order.

[Course brief](https://teaching.ultimerinc.com/#/P10/welcome)

Observed on this machine with 10 reservations per run and simulated email:
- synchronous median: 50.406 ms
- queued median: 0.017 ms
- queued sent=10 rejected=0 failed=0
