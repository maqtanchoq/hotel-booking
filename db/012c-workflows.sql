CREATE TABLE IF NOT EXISTS booking_outbox (
    id text PRIMARY KEY,
    booking_id text REFERENCES reservations (id),
    payload jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    sent_at timestamptz
);
CREATE INDEX IF NOT EXISTS booking_outbox_unsent ON booking_outbox (created_at, id)
    WHERE sent_at IS NULL;

CREATE TABLE IF NOT EXISTS booking_email_delivery (
    event_id text PRIMARY KEY,
    payload jsonb NOT NULL,
    delivered_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE IF NOT EXISTS booking_saga (
    id text PRIMARY KEY,
    request jsonb NOT NULL,
    booking_id text REFERENCES reservations (id),
    state text NOT NULL,
    changed_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE IF NOT EXISTS booking_saga_history (
    sequence bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    saga_id text NOT NULL REFERENCES booking_saga (id),
    state text NOT NULL,
    note text NOT NULL,
    recorded_at timestamptz NOT NULL DEFAULT clock_timestamp()
);
CREATE TABLE IF NOT EXISTS booking_revision (
    booking_id text NOT NULL REFERENCES reservations (id),
    machine text NOT NULL,
    version jsonb NOT NULL,
    note text NOT NULL,
    PRIMARY KEY (booking_id, machine)
);
