from contextlib import contextmanager
from datetime import date

from booking.reservations import Reservation, Stay


def reservation_from_row(row):
    booking_id, guest, room, arrival, departure, status = row
    return Reservation(booking_id, guest, room, Stay(arrival, departure), status)


class PostgresStore:
    def __init__(self, dsn, connect_timeout=5, outbox=False):
        import psycopg

        self.connect = lambda: psycopg.connect(dsn, connect_timeout=connect_timeout)
        self.outbox = outbox

    def all(self):
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT id, guest, room, arrival, departure, status FROM reservations"
            )
            return [reservation_from_row(row) for row in rows]

    def get(self, booking_id):
        with self.connect() as conn:
            row = conn.execute(
                "SELECT id, guest, room, arrival, departure, status FROM reservations WHERE id = %s",
                (booking_id,),
            ).fetchone()
        if row is None:
            raise KeyError(booking_id)
        return reservation_from_row(row)

    def save(self, booking):
        from psycopg.errors import ExclusionViolation

        try:
            with self.connect() as conn:
                if booking.status == "Cancelled":
                    conn.execute("UPDATE reservations SET status = %s WHERE id = %s",
                                 (booking.status, booking.id))
                else:
                    # Serialize room inserts before entering the GiST check.
                    conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                                 (booking.room,))
                    conn.execute(
                        """INSERT INTO reservations (id, guest, room, arrival, departure, status)
                           VALUES (%s, %s, %s, %s, %s, %s)""",
                        (booking.id, booking.guest, booking.room, booking.stay.start,
                         booking.stay.end, booking.status),
                    )
                    if self.outbox:
                        from psycopg.types.json import Jsonb

                        conn.execute(
                            "INSERT INTO booking_outbox (id, booking_id, payload) VALUES (%s, %s, %s)",
                            (f"booking-confirmed:{booking.id}", booking.id,
                             Jsonb({"booking_id": booking.id, "guest": booking.guest})),
                        )
        except ExclusionViolation as error:
            if error.diag.constraint_name == "reservations_no_overlap":
                raise ValueError("Unavailable") from error
            raise


    def book_once(self, key, fingerprint, operation):
        from psycopg.types.json import Jsonb

        with self.connect() as conn:
            claim = conn.execute(
                """INSERT INTO booking_idempotency (key, fingerprint)
                   VALUES (%s, %s) ON CONFLICT (key) DO NOTHING RETURNING key""",
                (key, Jsonb(fingerprint)),
            ).fetchone()
            if claim is None:
                saved, result = conn.execute(
                    "SELECT fingerprint, result FROM booking_idempotency WHERE key = %s", (key,)
                ).fetchone()
                if saved != fingerprint:
                    raise ValueError("IdempotencyKeyConflict")
                result[3:5] = map(date.fromisoformat, result[3:5])
                return reservation_from_row(result), False

            @contextmanager
            def shared_connection():
                yield conn

            store = object.__new__(PostgresStore)
            store.connect = shared_connection
            store.outbox = self.outbox
            booking = operation(store)
            result = [booking.id, booking.guest, booking.room, booking.stay.start.isoformat(),
                      booking.stay.end.isoformat(), booking.status]
            conn.execute("UPDATE booking_idempotency SET result = %s WHERE key = %s",
                         (Jsonb(result), key))
            return booking, True
