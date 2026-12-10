"""Persist a booking/payment saga and expose failed refunds for manual review."""
import argparse
from datetime import date
import json
import os

import psycopg
from psycopg.types.json import Jsonb

from booking.postgres import PostgresStore
from hotel import Hotel, Stay


class PaymentRefused(Exception):
    pass


class PaymentUnavailable(Exception):
    pass


class Saga:
    def __init__(self, bookings_dsn, payments_dsn):
        self.bookings_dsn = bookings_dsn
        self.payments_dsn = payments_dsn
        # The saga owns confirmation for this workflow. It must not enqueue a
        # booking-confirmed message while payment and confirmation are pending.
        self.hotel = Hotel(store=PostgresStore(bookings_dsn))

    def setup_payments(self):
        with psycopg.connect(self.payments_dsn) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS p12c_charge (
                    id text PRIMARY KEY, booking_id text NOT NULL,
                    cents integer NOT NULL CHECK (cents > 0), refunded boolean NOT NULL DEFAULT false
                )
            """)

    def start(self, saga_id, request):
        with psycopg.connect(self.bookings_dsn) as conn:
            conn.execute("""
                INSERT INTO booking_saga (id, request, state) VALUES (%s, %s, 'NEW')
                ON CONFLICT (id) DO NOTHING
            """, (saga_id, Jsonb(request)))
            saved = conn.execute("SELECT request FROM booking_saga WHERE id = %s",
                                 (saga_id,)).fetchone()[0]
            if saved != request:
                raise ValueError("Saga ID already belongs to different data")
        return self.run(saga_id)

    def _payment(self, saga_id, booking_id, request, refund=False):
        if not refund and request["charge_refused"]:
            raise PaymentRefused("charge declined")
        try:
            with psycopg.connect(self.payments_dsn) as conn:
                if refund:
                    refunded = conn.execute(
                        "UPDATE p12c_charge SET refunded = true WHERE id = %s AND booking_id = %s",
                        (saga_id, booking_id),
                    )
                    if refunded.rowcount != 1:
                        raise PaymentUnavailable("charge not found for this booking")
                else:
                    conn.execute("""
                        INSERT INTO p12c_charge (id, booking_id, cents) VALUES (%s, %s, %s)
                        ON CONFLICT (id) DO NOTHING
                    """, (saga_id, booking_id, request["cents"]))
        except psycopg.OperationalError as error:
            raise PaymentUnavailable("payment database unavailable") from error

    def run(self, saga_id, retry_refund=False):
        while True:
            with psycopg.connect(self.bookings_dsn) as conn:
                row = conn.execute(
                    "SELECT request, booking_id, state FROM booking_saga WHERE id = %s FOR UPDATE",
                    (saga_id,),
                ).fetchone()
                if row is None:
                    raise LookupError(saga_id)
                request, booking_id, state = row
                if state in ("COMPLETED", "CANCELLED", "REJECTED"):
                    return state
                if state == "NEEDS_REVIEW" and not retry_refund:
                    return state
                if state == "NEW":
                    stay = Stay(date.fromisoformat(request["arrival"]),
                                date.fromisoformat(request["departure"]))
                    try:
                        booking_id = self.hotel.book(request["guest"], request["room"], stay,
                                                     key=f"p12c:saga:{saga_id}:reserve").id
                        next_state, note = "RESERVED", "room held"
                    except ValueError as error:
                        if str(error) != "Unavailable":
                            raise
                        next_state, note = "REJECTED", "room unavailable"
                elif state == "RESERVED":
                    try:
                        self._payment(saga_id, booking_id, request)
                        next_state, note = "CHARGED", "payment recorded"
                    except PaymentRefused as error:
                        next_state, note = "RELEASE", str(error)
                elif state == "CHARGED":
                    if request["confirmation_fails"]:
                        next_state, note = "REFUND", "confirmation failed"
                    else:
                        event = Jsonb({"booking_id": booking_id, "guest": request["guest"]})
                        conn.execute("""
                            INSERT INTO booking_outbox (id, booking_id, payload) VALUES (%s, %s, %s)
                            ON CONFLICT (id) DO NOTHING
                        """, (f"booking-confirmed:{booking_id}", booking_id, event))
                        next_state, note = "COMPLETED", "confirmation queued"
                elif state in ("REFUND", "NEEDS_REVIEW"):
                    try:
                        if request["refund_fails"] and not retry_refund:
                            raise PaymentUnavailable("simulated refund outage")
                        self._payment(saga_id, booking_id, request, refund=True)
                        next_state, note = "RELEASE", "refund recorded"
                    except PaymentUnavailable as error:
                        next_state, note = "NEEDS_REVIEW", str(error)
                elif state == "RELEASE":
                    self.hotel.cancel(booking_id)
                    next_state, note = "CANCELLED", "room released"
                else:
                    raise ValueError(f"Unexpected saga state: {state}")
                conn.execute("""
                    UPDATE booking_saga SET booking_id = %s, state = %s, changed_at = clock_timestamp()
                    WHERE id = %s
                """, (booking_id, next_state, saga_id))
                conn.execute("INSERT INTO booking_saga_history (saga_id, state, note) VALUES (%s, %s, %s)",
                             (saga_id, next_state, note))
            if next_state == "NEEDS_REVIEW":
                return next_state

    def in_tray(self):
        with psycopg.connect(self.bookings_dsn) as conn:
            return conn.execute("""
                SELECT id, booking_id FROM booking_saga WHERE state = 'NEEDS_REVIEW'
                ORDER BY changed_at, id
            """).fetchall()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("start", "resume", "in-tray", "retry-refund"))
    parser.add_argument("--id")
    parser.add_argument("--request", help="JSON booking scenario")
    args = parser.parse_args()
    saga = Saga(os.environ["DATABASE_URL"], os.environ["PAYMENTS_DATABASE_URL"])
    saga.setup_payments()
    if args.action == "in-tray":
        for saga_id, booking_id in saga.in_tray():
            print(f"{saga_id} {booking_id}")
        return
    if not args.id:
        parser.error("--id is required")
    if args.action == "start":
        if not args.request:
            parser.error("start requires --request")
        with open(args.request, encoding="utf-8") as source:
            print(saga.start(args.id, json.load(source)))
    else:
        print(saga.run(args.id, retry_refund=args.action == "retry-refund"))


if __name__ == "__main__":
    main()
