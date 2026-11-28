CREATE TABLE IF NOT EXISTS reservations (
    id text PRIMARY KEY,
    guest text NOT NULL,
    room text NOT NULL,
    arrival date NOT NULL,
    departure date NOT NULL,
    status text NOT NULL CHECK (status IN ('Confirmed', 'Cancelled')),
    CHECK (arrival < departure)
);
CREATE INDEX IF NOT EXISTS reservations_room_dates ON reservations (room, arrival, departure);
