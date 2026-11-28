from booking.reservations import Reservation, Stay


def reservation_from_row(row):
    booking_id, guest, room, arrival, departure, status = row
    return Reservation(booking_id, guest, room, Stay(arrival, departure), status)


class PostgresStore:
    def __init__(self, dsn):
        import psycopg

        self.connect = lambda: psycopg.connect(dsn)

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
        with self.connect() as conn:
            conn.execute(
                """INSERT INTO reservations (id, guest, room, arrival, departure, status)
                   VALUES (%s, %s, %s, %s, %s, %s)
                   ON CONFLICT (id) DO UPDATE SET status = EXCLUDED.status""",
                (booking.id, booking.guest, booking.room, booking.stay.start,
                 booking.stay.end, booking.status),
            )
