from dataclasses import replace
import unittest

from booking.replica import ReplicaReads
from hotel import Hotel, InMemoryStore
from server import app


class UnavailableReplica:
    def get(self, booking_id):
        raise ConnectionError(booking_id)


class ReplicaTest(unittest.TestCase):
    def setUp(self):
        self.now = 100
        self.primary = Hotel()
        self.replica = InMemoryStore()
        self.hotel = ReplicaReads(self.primary, self.replica, clock=lambda: self.now,
                                  errors=(ConnectionError,))

    def request(self, method, path, body=None, cookie=""):
        headers = {}
        status, result = app(self.hotel, method, path, body, {"Cookie": cookie}, headers)
        return status, result, headers

    def book(self):
        body = {"guest": "Maya", "room": "R7",
                "arrival": "2026-11-12", "departure": "2026-11-14"}
        status, booking, headers = self.request("POST", "/reservations", body)
        self.assertEqual(201, status)
        return booking["id"], headers["Set-Cookie"].split(";", 1)[0]

    def test_two_clients_expiry_and_catchup(self):
        booking_id, cookie = self.book()
        url = f"/reservations/{booking_id}"
        self.assertEqual(404, self.request("GET", url)[0])
        self.assertEqual("replica", self.request("GET", url)[2]["Hotel-Read-From"])
        self.assertEqual(200, self.request("GET", url, cookie=cookie)[0])
        self.assertEqual("primary", self.request("GET", url, cookie=cookie)[2]["Hotel-Read-From"])
        self.assertEqual(404, self.request("GET", url, cookie=cookie + "x")[0])
        self.now += 5
        self.assertEqual(404, self.request("GET", url, cookie=cookie)[0])
        self.replica.save(replace(self.primary.view(booking_id)))
        self.assertEqual(200, self.request("GET", url, cookie=cookie)[0])

    def test_cancellation_and_replica_outage(self):
        booking_id, _ = self.book()
        url = f"/reservations/{booking_id}"
        self.replica.save(replace(self.primary.view(booking_id)))
        _, result, headers = self.request("DELETE", url)
        self.assertEqual("Cancelled", result["status"])
        cookie = headers["Set-Cookie"].split(";", 1)[0]
        self.assertEqual("Confirmed", self.request("GET", url)[1]["status"])
        self.assertEqual("Cancelled", self.request("GET", url, cookie=cookie)[1]["status"])
        self.hotel.replica = UnavailableReplica()
        result = self.request("GET", url)
        self.assertEqual("Cancelled", result[1]["status"])
        self.assertEqual("primary", result[2]["Hotel-Read-From"])
        self.book()
