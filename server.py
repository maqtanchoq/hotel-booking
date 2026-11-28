from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import time
from urllib.parse import parse_qs, urlsplit

from booking.cache import add_cache
from booking.postgres import PostgresStore
from booking.queue_sender import QueuedSender
from booking.replica import ReplicaReads
from hotel import Hotel, Stay


def stay_from(query):
    return Stay(date.fromisoformat(query["arrival"]), date.fromisoformat(query["departure"]))


def booking_data(booking):
    return {"id": booking.id, "guest": booking.guest, "room": booking.room,
            "arrival": booking.stay.start.isoformat(), "departure": booking.stay.end.isoformat(),
            "status": booking.status}


def app(hotel, method, target, body=None, headers=None):
    request = urlsplit(target)
    if method == "GET" and request.path == "/rooms":
        fields = {k: values[0] for k, values in parse_qs(request.query).items()}
        try:
            return 200, {"rooms": hotel.available(stay_from(fields))}
        except (KeyError, ValueError, TypeError):
            return 400, {"error": "InvalidDates"}
    if method == "POST" and request.path == "/reservations":
        try:
            guest, room = body["guest"], body["room"]
            if not all(isinstance(value, str) and value.strip() for value in (guest, room)):
                return 400, {"error": "InvalidInput"}
            key = (headers or {}).get("Idempotency-Key")
            if key is not None and (not key.strip() or len(key) > 128):
                return 400, {"error": "InvalidIdempotencyKey"}
            return 201, booking_data(hotel.book(guest, room, stay_from(body), key=key))
        except ValueError as error:
            outcome = str(error)
            if outcome in ("Unavailable", "IdempotencyKeyConflict"):
                return 409, {"error": outcome}
            return 400, {"error": outcome if outcome in ("UnknownRoom", "InvalidDates") else "InvalidInput"}
        except (KeyError, TypeError):
            return 400, {"error": "InvalidInput"}
    parts = request.path.strip("/").split("/")
    if len(parts) == 2 and parts[0] == "reservations" and method in ("GET", "DELETE"):
        try:
            if method == "DELETE":
                hotel.cancel(parts[1])
            return 200, booking_data(hotel.view(parts[1]))
        except KeyError:
            return 404, {"error": "NotFound"}
    return 404, {"error": "NotFound"}


def serve(hotel, host="127.0.0.1", port=8080):
    class Handler(BaseHTTPRequestHandler):
        def handle_request(self):
            body = None
            try:
                if self.command == "POST":
                    size = int(self.headers.get("Content-Length", "0"))
                    if not 0 < size <= 16_384:
                        raise ValueError("Invalid length")
                    body = json.loads(self.rfile.read(size))
                status, result = app(hotel, self.command, self.path, body, self.headers)
            except (ValueError, UnicodeDecodeError):
                status, result = 400, {"error": "InvalidBody"}
            payload = json.dumps(result).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        do_GET = do_POST = do_DELETE = handle_request

    with ThreadingHTTPServer((host, port), Handler) as server:
        server.serve_forever()


if __name__ == "__main__":
    dsn = os.environ.get("DATABASE_URL")
    delay = float(os.environ.get("SIMULATED_EMAIL_SECONDS", "0.05"))
    sender = QueuedSender(lambda booking: time.sleep(delay))
    try:
        hotel = Hotel(store=PostgresStore(dsn) if dsn else None, sender=sender)
        redis_url = os.environ.get("REDIS_URL")
        if redis_url:
            hotel = add_cache(hotel, redis_url)
        replica_url = os.environ.get("REPLICA_DATABASE_URL")
        if replica_url and dsn:
            from psycopg import OperationalError

            hotel = ReplicaReads(hotel, PostgresStore(replica_url), errors=(OperationalError,))
        serve(hotel)
    finally:
        sender.close()
