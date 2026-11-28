CREATE TABLE booking_idempotency (key text PRIMARY KEY, fingerprint jsonb NOT NULL, result jsonb);
