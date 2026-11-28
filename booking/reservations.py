from dataclasses import dataclass, replace
from datetime import date
from threading import Lock
from typing import Protocol
from uuid import uuid4

from booking.notifications import SilentSender
from booking.rooms import RoomCatalog


@dataclass(frozen=True)
class Stay:
    start: date
    end: date

    def overlaps(self, other):
        return self.start < other.end and other.start < self.end


@dataclass
class Reservation:
    id: str
    guest: str
    room: str
    stay: Stay
    status: str = "Confirmed"


class ReservationStore(Protocol):
    def all(self) -> list[Reservation]: ...
    def save(self, booking: Reservation) -> None: ...
    def get(self, booking_id: str) -> Reservation: ...


class InMemoryStore:
    def __init__(self):
        self.bookings = {}

    def all(self):
        return list(self.bookings.values())

    def save(self, booking):
        self.bookings[booking.id] = booking

    def get(self, booking_id):
        return self.bookings[booking_id]


class Hotel:
    def __init__(self, rooms=("R7", "R8"), store=None, sender=None):
        self._writes = Lock()
        self._idempotency_lock = Lock()
        self._idempotency = {}
        self.rooms = RoomCatalog(rooms)
        self.store = store if store is not None else InMemoryStore()
        self.sender = sender if sender is not None else SilentSender()

    def available(self, stay):
        if stay.start >= stay.end:
            raise ValueError("InvalidDates")
        occupied = {booking.room for booking in self.store.all()
                    if booking.status == "Confirmed" and booking.stay.overlaps(stay)}
        return [room for room in self.rooms.list_bookable() if room not in occupied]

    def _reserve(self, guest, room, stay):
        if stay.start >= stay.end:
            raise ValueError("InvalidDates")
        if room not in self.rooms.list_bookable():
            raise ValueError("UnknownRoom")
        with self._writes:
            if room not in self.available(stay):
                raise ValueError("Unavailable")
            booking = Reservation(uuid4().hex, guest, room, stay)
            self.store.save(booking)
        return booking

    def book(self, guest, room, stay, key=None):
        if key is None:
            booking = self._reserve(guest, room, stay)
            created = True
        else:
            fingerprint = [guest, room, stay.start.isoformat(), stay.end.isoformat()]
            if hasattr(self.store, "book_once"):
                def perform(store):
                    return Hotel(self.rooms.list_bookable(), store=store)._reserve(guest, room, stay)

                booking, created = self.store.book_once(key, fingerprint, perform)
            else:
                with self._idempotency_lock:
                    saved = self._idempotency.get(key)
                    if saved is not None:
                        if saved[0] != fingerprint:
                            raise ValueError("IdempotencyKeyConflict")
                        return replace(saved[1])
                    booking = self._reserve(guest, room, stay)
                    self._idempotency[key] = (fingerprint, replace(booking))
                    created = True
        if created:
            self.sender.send(booking)
        return booking

    def view(self, booking_id):
        return self.store.get(booking_id)

    def cancel(self, booking_id):
        with self._writes:
            booking = self.view(booking_id)
            booking.status = "Cancelled"
            self.store.save(booking)
