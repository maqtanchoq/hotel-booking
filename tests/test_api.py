import unittest

from hotel import Hotel
from server import app


class ApiTest(unittest.TestCase):
    def test_booking_lifecycle(self):
        hotel = Hotel()
        search = "/rooms?arrival=2026-11-12&departure=2026-11-14"
        self.assertEqual((200, {"rooms": ["R7", "R8"]}), app(hotel, "GET", search))
        body = dict(guest="Maya", room="R7", arrival="2026-11-12", departure="2026-11-14")
        status, booked = app(hotel, "POST", "/reservations", body)
        self.assertEqual(201, status)
        url = f"/reservations/{booked['id']}"
        self.assertEqual((200, booked), app(hotel, "GET", url))
        self.assertEqual(409, app(hotel, "POST", "/reservations", body)[0])
        self.assertEqual("Cancelled", app(hotel, "DELETE", url)[1]["status"])
        self.assertEqual((200, {"rooms": ["R7", "R8"]}), app(hotel, "GET", search))
        self.assertEqual(404, app(hotel, "GET", "/reservations/missing")[0])
        self.assertEqual(400, app(hotel, "GET", "/rooms")[0])
