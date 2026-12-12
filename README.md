# Hotel booking

ASDA course portfolio. The course progression and how to demonstrate it are described in the [Uzbek walkthrough](docs/loyiha-tushuntirishi.md).

## GitHub Codespaces demo

On GitHub, open **Code → Codespaces → Create codespace on main**. The workspace starts
the Python API and PostgreSQL. The **Ports** tab shows the private API on port 8080.
To show the booking, rejected overlap, and PostgreSQL row in the Codespaces terminal:

```bash
python -m labs.codespaces_demo
python -m unittest discover -s tests -v
```

The demo creates and then cancels its own reservation. Its terminal output shows the
HTTP responses, the exclusion constraint, and the database row for that reservation.
See [the demo code](labs/codespaces_demo.py) and [database setup](compose.yaml).

- [P01 — Concert-ticket booking baseline](docs/p01-ticket-baseline.md)
- [P02 — Process lifecycle lab](docs/p02-process-lifecycle.md)
- [P03 — Requirements and first hotel model](docs/requirements.md)
- [P04 — Refactoring and regression tests](docs/p04-refactoring.md)
- [P05 — Bounded contexts](docs/p05-contexts.md)
- [P06 — Module boundaries](docs/p06-modules.md)
- [P07 — Capacity and HTTP API](docs/p07-api.md)
- [P08 — Redis cache](docs/p08-cache.md)
- [P09 — Double-booking protection](docs/p09-concurrency.md)
- [P10 — Bounded delivery queue](docs/p10-queue.md)
- [P11 — Safe retries](docs/p11-retries.md)
- [P12 — Replica reads](docs/p12-replica.md)
- [P12b — Two-phase commit](docs/p12b-two-phase-commit.md)
- [P12c — Outbox, saga and version conflicts](docs/p12c-outbox-saga.md)

Editable diagrams: [UML](docs/diagrams.drawio), [context map](docs/context-map.drawio), [P12 series](docs/p12-architecture.drawio).
