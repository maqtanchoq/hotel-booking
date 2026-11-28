from dataclasses import replace
import unittest

from booking.replica import ReplicaReads
from hotel import Hotel, InMemoryStore
from test_hotel import stay


class ReplicaTest(unittest.TestCase):
    def test_recent_booking_and_cancellation_read_primary(self):
        current_time = 1
        primary, replica = Hotel(), InMemoryStore()
        routed = ReplicaReads(primary, replica, clock=lambda: current_time)
        booking = routed.book("Maya", "R7", stay(12, 14))
        self.assertEqual("Confirmed", routed.view(booking.id).status)
        replica.save(replace(booking))
        routed.cancel(booking.id)
        self.assertEqual("Cancelled", routed.view(booking.id).status)
        current_time += 6
        self.assertEqual("Confirmed", routed.view(booking.id).status)
        replica.save(replace(primary.view(booking.id)))
        self.assertEqual("Cancelled", routed.view(booking.id).status)
