# P07 — Capacity, HTTP and PostgreSQL

Planning assumptions: 12,000 searches and 600 booking attempts per day. Average arrival rates are 0.139 searches/s and 0.007 bookings/s. If 10% of both totals land in a 5-minute burst, plan for 4 searches/s and 0.2 bookings/s in the burst. At 100 ms per request, Little's law gives about 0.42 concurrent requests at that load. At 600 confirmed bookings per day and 1 KiB per persisted row including an index estimate, one year is about 214 MiB. Actual rates and row sizes need measurement.

Install requirements, create a PostgreSQL database, apply db/schema.sql with psql, export DATABASE_URL and run python server.py. Without DATABASE_URL the API uses the in-memory adapter. See openapi.yaml for date fields and status codes. The unit test runs through the same API dispatcher with in-memory storage.

[Course brief](https://teaching.ultimerinc.com/#/P07/welcome)
