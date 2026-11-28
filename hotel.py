from dataclasses import dataclass
from datetime import date
from typing import Protocol
from uuid import uuid4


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


class NotificationSender(Protocol):
    def send(self, booking: Reservation) -> None: ...


class InMemoryStore:
    def __init__(self):
        self.bookings = {}

    def all(self):
        return list(self.bookings.values())

    def save(self, booking):
        self.bookings[booking.id] = booking

    def get(self, booking_id):
        return self.bookings[booking_id]


class SilentSender:
    def send(self, booking):
        pass


class Hotel:
    def __init__(self, rooms=("R7", "R8"), store=None, sender=None):
        self.rooms = tuple(rooms)
        self.store = store if store is not None else InMemoryStore()
        self.sender = sender if sender is not None else SilentSender()

    def available(self, stay):
        if stay.start >= stay.end:
            raise ValueError("InvalidDates")
        occupied = {booking.room for booking in self.store.all()
                    if booking.status == "Confirmed" and booking.stay.overlaps(stay)}
        return [room for room in self.rooms if room not in occupied]

    def book(self, guest, room, stay):
        if stay.start >= stay.end:
            raise ValueError("InvalidDates")
        if room not in self.rooms:
            raise ValueError("UnknownRoom")
        if room not in self.available(stay):
            raise ValueError("Unavailable")
        booking = Reservation(uuid4().hex, guest, room, stay)
        self.store.save(booking)
        self.sender.send(booking)
        return booking

    def view(self, booking_id):
        return self.store.get(booking_id)

    def cancel(self, booking_id):
        booking = self.view(booking_id)
        booking.status = "Cancelled"
        self.store.save(booking)
