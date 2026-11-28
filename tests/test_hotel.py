from datetime import date
import unittest

from hotel import Hotel, InMemoryStore, Stay


def stay(first, last):
    return Stay(date(2026, 11, first), date(2026, 11, last))


class RecordingSender:
    def __init__(self):
        self.sent = []

    def send(self, booking):
        self.sent.append(booking.id)


class HotelTest(unittest.TestCase):
    def setUp(self):
        self.sender = RecordingSender()
        self.hotel = Hotel(store=InMemoryStore(), sender=self.sender)

    def test_empty_search_and_lookup(self):
        self.assertEqual(["R7", "R8"], self.hotel.available(stay(12, 14)))
        booking = self.hotel.book("Maya", "R7", stay(12, 14))
        self.assertEqual(booking, self.hotel.view(booking.id))
        self.assertEqual([booking.id], self.sender.sent)

    def test_overlap_and_checkout_boundary(self):
        self.hotel.book("Maya", "R7", stay(12, 14))
        with self.assertRaisesRegex(ValueError, "^Unavailable$"):
            self.hotel.book("Omar", "R7", stay(13, 15))
        self.assertEqual("Confirmed", self.hotel.book("Nora", "R7", stay(14, 16)).status)
        self.assertEqual(2, len(self.sender.sent))

    def test_invalid_dates_and_unknown_rooms(self):
        with self.assertRaisesRegex(ValueError, "^InvalidDates$"):
            self.hotel.book("Maya", "R7", stay(14, 14))
        with self.assertRaisesRegex(ValueError, "^UnknownRoom$"):
            self.hotel.book("Maya", "R99", stay(12, 14))
        self.assertEqual([], self.sender.sent)

    def test_cancellation_makes_room_available(self):
        booking = self.hotel.book("Maya", "R7", stay(12, 14))
        self.hotel.cancel(booking.id)
        self.assertEqual("Cancelled", self.hotel.view(booking.id).status)
        self.assertIn("R7", self.hotel.available(stay(12, 14)))
