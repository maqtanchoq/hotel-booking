from dataclasses import dataclass
from datetime import date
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


class Hotel:
    def __init__(self, rooms=("R7", "R8")):
        self.rooms = tuple(rooms)
        self.reservations = {}

    def available(self, stay):
        if stay.start >= stay.end:
            raise ValueError("InvalidDates")
        occupied = {booking.room for booking in self.reservations.values()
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
        self.reservations[booking.id] = booking
        return booking

    def view(self, booking_id):
        return self.reservations[booking_id]

    def cancel(self, booking_id):
        self.view(booking_id).status = "Cancelled"
