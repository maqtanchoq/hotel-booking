# P04 — Refactor without changing booking behavior

The P03 verification established search, booking, overlap rejection, cancellation, and lookup. Run the equivalent regression checks with `python -m unittest discover -s tests -v`.

Hotel owns the workflow. ReservationStore owns retrieval and persistence, and NotificationSender owns delivery. Each provider can be replaced without editing booking rules. For example, RecordingSender is plugged in during the test and records the accepted booking ID. Rejected bookings never invoke it.

The in-memory provider and silent notification sender preserve the original application's behavior. The seams allow independent tests and later adapters without bringing network or storage setup into the unit tests.

[Course brief](https://teaching.ultimerinc.com/#/P04/welcome)
