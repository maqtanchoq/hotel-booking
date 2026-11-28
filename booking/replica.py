from threading import Lock
from time import monotonic


class ReplicaReads:
    def __init__(self, hotel, replica, window=5, clock=monotonic, errors=()):
        self.hotel = hotel
        self.replica = replica
        self.window = window
        self.clock = clock
        self.replica_errors = (KeyError,) + errors
        self._pins = {}
        self._lock = Lock()

    def _pin(self, key):
        with self._lock:
            now = self.clock()
            self._pins = {k: expiry for k, expiry in self._pins.items() if expiry > now}
            self._pins[key] = now + self.window

    def available(self, stay):
        return self.hotel.available(stay)

    def book(self, guest, room, stay, key=None):
        booking = self.hotel.book(guest, room, stay, key)
        self._pin(booking.id)
        return booking

    def cancel(self, booking_id):
        self.hotel.cancel(booking_id)
        self._pin(booking_id)

    def view(self, booking_id):
        with self._lock:
            pinned = self._pins.get(booking_id, 0) > self.clock()
        if not pinned:
            try:
                return self.replica.get(booking_id)
            except self.replica_errors:
                pass
        return self.hotel.view(booking_id)
