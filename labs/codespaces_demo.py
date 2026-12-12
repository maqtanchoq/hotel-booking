"""Show the booking API and its PostgreSQL results in a Codespaces terminal."""

import json
import os
from datetime import date, timedelta
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import psycopg


def request(method, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    req = Request(f"http://127.0.0.1:8080{path}", data=data, method=method,
                  headers={"Content-Type": "application/json"})
    try:
        response = urlopen(req, timeout=10)
    except HTTPError as error:
        response = error
    with response:
        result = json.load(response)
        print(method, path, "->", response.status, result)
        return response.status, result


def available_dates():
    base = date.today() + timedelta(days=90)
    for offset in range(30):
        arrival = base + timedelta(days=offset * 2)
        dates = {"arrival": arrival.isoformat(),
                 "departure": (arrival + timedelta(days=2)).isoformat()}
        status, result = request("GET", f"/rooms?{urlencode(dates)}")
        if status != 200:
            raise RuntimeError(f"Room search failed: HTTP {status}")
        if result["rooms"]:
            return dates, result["rooms"][0]
    raise RuntimeError("No available room was found for the demo.")


def main():
    with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as conn:
        identity = conn.execute("SELECT current_database(), pg_is_in_recovery()").fetchone()
        print("PostgreSQL baza va replika holati:", identity)
        constraint = conn.execute(
            "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
            "WHERE conrelid = 'reservations'::regclass AND conname = 'reservations_no_overlap'"
        ).fetchone()
        if constraint is None:
            raise RuntimeError("reservations_no_overlap is missing.")
        print("PostgreSQL qoidasining SQL ta’rifi:", constraint[0])
        dates, room = available_dates()
        payload = dict(dates, room=room, guest="Codespaces demo")
        status, booking = request("POST", "/reservations", payload)
        if status != 201:
            raise RuntimeError(f"Booking failed: HTTP {status}")
        booking_id = booking["id"]
        path = f"/reservations/{booking_id}"
        try:
            status, conflict = request("POST", "/reservations", dict(payload, guest="Second demo guest"))
            if status != 409 or conflict.get("error") != "Unavailable":
                raise RuntimeError("Expected the overlapping request to return 409 Unavailable.")
            query = "SELECT id, room, arrival, departure, status FROM reservations WHERE id = %s"
            row = conn.execute(query, (booking_id,)).fetchone()
            if row is None or row[-1] != "Confirmed":
                raise RuntimeError("The API booking is not confirmed in PostgreSQL.")
            print("SQL:", query)
            print("PostgreSQL natijasi:", row)
        finally:
            status, cancelled = request("DELETE", path)
            if status != 200 or cancelled.get("status") != "Cancelled":
                raise RuntimeError("The demo room was not released.")
        print("Demo OK: bron PostgreSQL’da tasdiqlandi, ikkinchi bron rad etildi, xona bo‘shatildi.")


if __name__ == "__main__":
    main()
