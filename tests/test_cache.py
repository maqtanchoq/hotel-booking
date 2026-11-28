import unittest

from booking.cache import CachedSearch
from test_hotel import stay
from hotel import Hotel


class MemoryRedis:
    def __init__(self):
        self.data = {}

    def get(self, key):
        return self.data.get(key)

    def setex(self, key, expiry, value):
        self.data[key] = value

    def incr(self, key):
        self.data[key] = str(int(self.data.get(key, "0")) + 1)


class CacheTest(unittest.TestCase):
    def test_stale_search_and_invalidation(self):
        hotel = Hotel()
        cache = CachedSearch(hotel, MemoryRedis())
        dates = stay(12, 14)
        self.assertEqual(["R7", "R8"], cache.available(dates))
        booking = hotel.book("Maya", "R7", dates)
        self.assertEqual(["R7", "R8"], cache.available(dates))
        with self.assertRaisesRegex(ValueError, "Unavailable"):
            cache.book("Omar", "R7", dates)
        cache.book("Nora", "R8", dates)
        self.assertEqual([], cache.available(dates))
        cache.cancel(booking.id)
        self.assertEqual(["R7"], cache.available(dates))
