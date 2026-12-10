from hmac import compare_digest, digest
from http.cookies import CookieError, SimpleCookie
from secrets import token_bytes
from time import time


class ReplicaReads:
    cookie_name = "hotel-wrote-at"

    def __init__(self, hotel, replica, window=5, clock=time, errors=(), secret=None):
        self.hotel = hotel
        self.replica = replica
        self.window = window
        self.clock = clock
        self.errors = errors
        self.secret = secret or token_bytes(32)

    def _signature(self, stamp):
        return digest(self.secret, stamp.encode("ascii"), "sha256").hex()

    def write_cookie(self):
        stamp = str(int(self.clock() * 1000))
        token = f"{stamp}.{self._signature(stamp)}"
        return f"{self.cookie_name}={token}; Max-Age={self.window}; Path=/; HttpOnly; SameSite=Lax"

    def _recent_write(self, header):
        cookie = SimpleCookie()
        try:
            cookie.load(header)
            stamp, signature = cookie[self.cookie_name].value.split(".", 1)
            if not stamp.isascii() or not stamp.isdecimal() or len(stamp) > 16:
                return False
            age = int(self.clock() * 1000) - int(stamp)
            return (
                0 <= age < self.window * 1000
                and compare_digest(signature.encode(), self._signature(stamp).encode("ascii"))
            )
        except (CookieError, KeyError, ValueError):
            return False

    def available(self, stay):
        return self.hotel.available(stay)

    def book(self, guest, room, stay, key=None):
        return self.hotel.book(guest, room, stay, key)

    def cancel(self, booking_id):
        self.hotel.cancel(booking_id)

    def view(self, booking_id):
        return self.hotel.view(booking_id)

    def read(self, booking_id, cookie=""):
        if not self._recent_write(cookie):
            try:
                return self.replica.get(booking_id), "replica"
            except KeyError:
                return None, "replica"
            except self.errors:
                pass
        try:
            return self.view(booking_id), "primary"
        except KeyError:
            return None, "primary"
