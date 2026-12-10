"""Relay durable booking notifications to RabbitMQ and record simulated delivery."""
import argparse
import json
import os

import psycopg
from psycopg.types.json import Jsonb

QUEUE = "hotel.booking-confirmed"


def relay_one(dsn, publish, after_publish=None):
    with psycopg.connect(dsn) as conn:
        row = conn.execute("""
            SELECT id, payload FROM booking_outbox WHERE sent_at IS NULL
            ORDER BY created_at, id LIMIT 1 FOR UPDATE SKIP LOCKED
        """).fetchone()
        if row is None:
            return False
        event_id, payload = row
        publish(event_id, payload)
        if after_publish is not None:
            after_publish()
        conn.execute("UPDATE booking_outbox SET sent_at = clock_timestamp() WHERE id = %s",
                     (event_id,))
        return True


def record_delivery(dsn, event_id, payload):
    """The persisted row is the lab's simulated email side effect."""
    with psycopg.connect(dsn) as conn:
        result = conn.execute("""
            INSERT INTO booking_email_delivery (event_id, payload) VALUES (%s, %s)
            ON CONFLICT (event_id) DO NOTHING
        """, (event_id, Jsonb(payload)))
        return result.rowcount == 1


def main():
    import pika

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=("relay", "receiver"))
    parser.add_argument("--crash-after-publish", action="store_true")
    args = parser.parse_args()
    dsn = os.environ["DATABASE_URL"]
    params = pika.URLParameters(os.environ["AMQP_URL"])
    with pika.BlockingConnection(params) as connection:
        channel = connection.channel()
        channel.queue_declare(queue=QUEUE, durable=True)
        if args.role == "relay":
            channel.confirm_delivery()

            def publish(event_id, payload):
                channel.basic_publish(
                    exchange="", routing_key=QUEUE, mandatory=True,
                    body=json.dumps(payload).encode(),
                    properties=pika.BasicProperties(
                        message_id=event_id, delivery_mode=2, content_type="application/json",
                    ),
                )

            def after_publish():
                if args.crash_after_publish:
                    os._exit(72)

            while relay_one(dsn, publish, after_publish):
                pass
        else:
            while True:
                method, props, body = channel.basic_get(QUEUE, auto_ack=False)
                if method is None:
                    break
                if not props.message_id:
                    channel.basic_reject(method.delivery_tag, requeue=False)
                    continue
                try:
                    delivered = record_delivery(dsn, props.message_id, json.loads(body))
                except (ValueError, UnicodeDecodeError):
                    channel.basic_reject(method.delivery_tag, requeue=False)
                    continue
                channel.basic_ack(method.delivery_tag)
                print(f"{props.message_id}: {'recorded' if delivered else 'duplicate'}")


if __name__ == "__main__":
    main()
