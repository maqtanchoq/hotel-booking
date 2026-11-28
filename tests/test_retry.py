import unittest

from booking.retry import retry_booking
from hotel import Hotel
from server import app
from test_hotel import RecordingSender


class RetryTest(unittest.TestCase):
    def test_saved_response_is_replayed_after_client_timeout(self):
        sender = RecordingSender()
        hotel = Hotel(sender=sender)
        body = dict(guest="Maya", room="R7", arrival="2026-11-12", departure="2026-11-14")
        saved = []

        def send(payload, key, timeout):
            result = app(hotel, "POST", "/reservations", payload, {"Idempotency-Key": key})
            saved.append(result)
            if len(saved) == 1:
                raise TimeoutError
            return result

        result = retry_booking(send, body, "key-1", pause=lambda _: None)
        self.assertEqual(saved[0], result)
        self.assertEqual(201, result[0])
        self.assertEqual(1, len(hotel.store.all()))
        self.assertEqual([result[1]["id"]], sender.sent)
        different = body | {"guest": "Omar"}
        self.assertEqual((409, {"error": "IdempotencyKeyConflict"}),
                         app(hotel, "POST", "/reservations", different, {"Idempotency-Key": "key-1"}))
