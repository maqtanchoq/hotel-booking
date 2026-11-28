from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import unittest

from hotel import Hotel
from server import app
from test_hotel import stay


class ConcurrencyTest(unittest.TestCase):
    def test_two_requests_for_same_room(self):
        barrier = Barrier(2)
        hotel = Hotel()

        def attempt(guest):
            barrier.wait(timeout=5)
            body = dict(guest=guest, room="R7", arrival="2026-11-12", departure="2026-11-14")
            return app(hotel, "POST", "/reservations", body)[0]

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = sorted(pool.map(attempt, ("Maya", "Omar")))
        self.assertEqual([201, 409], results)
        self.assertEqual(1, len(hotel.store.all()))
        self.assertIn("R7", hotel.available(stay(14, 16)))
