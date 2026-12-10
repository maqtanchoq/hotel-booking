"""Two-phase booking lab, using separate PostgreSQL servers."""
import argparse
from contextlib import contextmanager
from datetime import date
import os
from time import perf_counter
from uuid import UUID, uuid4

import psycopg
from psycopg import sql


class Coordinator:
    def __init__(self, bookings_dsn, payments_dsn):
        if bookings_dsn == payments_dsn:
            raise ValueError("Provide separate booking and payment DSNs")
        self.bookings_dsn = bookings_dsn
        self.payments_dsn = payments_dsn

    def setup(self):
        with psycopg.connect(self.bookings_dsn, autocommit=True) as bookings:
            bookings.execute("""
                CREATE TABLE IF NOT EXISTS p12b_booking (
                    id uuid PRIMARY KEY, room text NOT NULL, night date NOT NULL,
                    UNIQUE (room, night)
                )
            """)
            bookings.execute("""
                CREATE TABLE IF NOT EXISTS p12b_decision (
                    id uuid PRIMARY KEY, decision text CHECK (decision IN ('commit', 'abort'))
                )
            """)
        with psycopg.connect(self.payments_dsn, autocommit=True) as payments:
            payments.execute("""
                CREATE TABLE IF NOT EXISTS p12b_payment (
                    booking_id uuid PRIMARY KEY, cents integer NOT NULL CHECK (cents > 0)
                )
            """)

    @contextmanager
    def decision_connection(self, operation_id):
        with psycopg.connect(self.bookings_dsn, autocommit=True) as conn:
            conn.execute("SELECT pg_advisory_lock(hashtextextended(%s, 0))",
                         (f"p12b:{operation_id}",))
            yield conn

    @staticmethod
    def _finish(conn, gid, decision):
        exists = conn.execute("SELECT 1 FROM pg_prepared_xacts WHERE gid = %s "
                              "AND database = current_database()", (gid,)).fetchone()
        if exists:
            command = sql.SQL("COMMIT PREPARED") if decision == "commit" else sql.SQL("ROLLBACK PREPARED")
            conn.execute(sql.SQL("{} {}").format(command, sql.Literal(gid)))

    def _finish_both(self, operation_id, decision):
        for dsn, side in ((self.bookings_dsn, "booking"), (self.payments_dsn, "payment")):
            with psycopg.connect(dsn, autocommit=True) as conn:
                self._finish(conn, f"p12b:{operation_id}:{side}", decision)

    @staticmethod
    def _insert_booking(conn, operation_id, room, night):
        conn.execute("INSERT INTO p12b_booking VALUES (%s, %s, %s)",
                     (operation_id, room, night))

    @staticmethod
    def _insert_payment(conn, operation_id, cents):
        conn.execute("INSERT INTO p12b_payment VALUES (%s, %s)", (operation_id, cents))

    def naive(self, operation_id, room, night, cents):
        with psycopg.connect(self.bookings_dsn) as bookings:
            self._insert_booking(bookings, operation_id, room, night)
        with psycopg.connect(self.payments_dsn) as payments:
            self._insert_payment(payments, operation_id, cents)

    def atomic(self, operation_id, room, night, cents, crash=None):
        with self.decision_connection(operation_id) as log:
            log.execute("INSERT INTO p12b_decision (id) VALUES (%s)", (operation_id,))
            decision = "abort"
            try:
                actions = (
                    (self.bookings_dsn, "booking", self._insert_booking, (room, night)),
                    (self.payments_dsn, "payment", self._insert_payment, (cents,)),
                )
                for dsn, side, insert, values in actions:
                    with psycopg.connect(dsn, autocommit=True) as conn:
                        conn.execute("BEGIN")
                        insert(conn, operation_id, *values)
                        gid = sql.Literal(f"p12b:{operation_id}:{side}")
                        conn.execute(sql.SQL("PREPARE TRANSACTION {}").format(gid))
                if crash == "prepared":
                    os._exit(70)
                decision = "commit"
            finally:
                # Autocommit makes the decision durable before either participant is finished.
                log.execute("UPDATE p12b_decision SET decision = %s WHERE id = %s",
                            (decision, operation_id))
                if crash == "decided" and decision == "commit":
                    os._exit(71)
                self._finish_both(operation_id, decision)

    def recover(self, operation_id):
        with self.decision_connection(operation_id) as log:
            row = log.execute("SELECT decision FROM p12b_decision WHERE id = %s",
                              (operation_id,)).fetchone()
            if row is None:
                raise LookupError(operation_id)
            decision = row[0] or "abort"
            if row[0] is None:
                log.execute("UPDATE p12b_decision SET decision = 'abort' WHERE id = %s",
                            (operation_id,))
            self._finish_both(operation_id, decision)
            return decision

    def locks(self, operation_id):
        for dsn, side in ((self.bookings_dsn, "booking"), (self.payments_dsn, "payment")):
            with psycopg.connect(dsn) as conn:
                rows = conn.execute("""
                    SELECT l.locktype, l.mode, l.relation::regclass::text
                    FROM pg_locks AS l
                    WHERE l.pid IS NULL AND l.virtualtransaction IN (
                        SELECT x.virtualtransaction
                        FROM pg_locks AS x JOIN pg_prepared_xacts AS p
                          ON x.transactionid = p.transaction
                        WHERE x.pid IS NULL AND p.gid = %s
                    )
                    ORDER BY l.locktype, l.mode, l.relation
                """, (f"p12b:{operation_id}:{side}",)).fetchall()
            yield side, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("setup", "naive", "atomic", "locks", "recover"))
    parser.add_argument("--id", type=UUID)
    parser.add_argument("--room", default="R7")
    parser.add_argument("--night", type=date.fromisoformat, default=date(2026, 11, 12))
    parser.add_argument("--cents", type=int, default=1000)
    parser.add_argument("--crash", choices=("prepared", "decided"))
    args = parser.parse_args()
    coordinator = Coordinator(os.environ["DATABASE_URL"], os.environ["PAYMENTS_DATABASE_URL"])
    if args.action == "setup":
        coordinator.setup()
        return
    if args.action in ("locks", "recover") and args.id is None:
        parser.error(f"{args.action} requires --id")
    operation_id = args.id or uuid4()
    print(f"operation={operation_id}", flush=True)
    started = perf_counter()
    if args.action == "locks":
        for side, locks in coordinator.locks(operation_id):
            print(f"{side}: {locks}")
    elif args.action == "recover":
        print(coordinator.recover(operation_id))
    elif args.action == "naive":
        coordinator.naive(operation_id, args.room, args.night, args.cents)
    else:
        coordinator.atomic(operation_id, args.room, args.night, args.cents, args.crash)
    print(f"{args.action}: {(perf_counter() - started) * 1000:.3f} ms")


if __name__ == "__main__":
    main()
