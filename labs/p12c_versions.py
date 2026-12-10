"""Compare independent revisions of one booking without overwriting either."""
import argparse
import json
import os

import psycopg
from psycopg.types.json import Jsonb


def compare(left, right):
    machines = left.keys() | right.keys()
    before = any(left.get(machine, 0) < right.get(machine, 0) for machine in machines)
    after = any(left.get(machine, 0) > right.get(machine, 0) for machine in machines)
    if before and after:
        return "conflict"
    if before:
        return "before"
    if after:
        return "after"
    return "equal"


def save_revision(dsn, booking_id, machine, note, base):
    with psycopg.connect(dsn) as conn:
        conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                     (f"p12c:revision:{booking_id}:{machine}",))
        current = conn.execute("""
            SELECT version FROM booking_revision WHERE booking_id = %s AND machine = %s
        """, (booking_id, machine)).fetchone()
        clock = dict(base)
        if current:
            for node, value in current[0].items():
                clock[node] = max(clock.get(node, 0), value)
        clock[machine] = clock.get(machine, 0) + 1
        conn.execute("""
            INSERT INTO booking_revision (booking_id, machine, version, note)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (booking_id, machine) DO UPDATE SET
                version = EXCLUDED.version, note = EXCLUDED.note
        """, (booking_id, machine, Jsonb(clock), note))
        return clock


def report(dsn, booking_id, left, right):
    with psycopg.connect(dsn) as conn:
        records = conn.execute("""
            SELECT machine, version, note FROM booking_revision
            WHERE booking_id = %s AND machine = ANY(%s)
        """, (booking_id, [left, right])).fetchall()
    revisions = {machine: {"vector": vector, "note": note} for machine, vector, note in records}
    return {"outcome": compare(revisions[left]["vector"], revisions[right]["vector"]),
            "revisions": revisions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("booking_id")
    args = parser.parse_args()
    dsn = os.environ["DATABASE_URL"]
    save_revision(dsn, args.booking_id, "front-desk", "Guest requested late checkout", {})
    save_revision(dsn, args.booking_id, "mobile", "Guest requested early checkout", {})
    print(json.dumps(report(dsn, args.booking_id, "front-desk", "mobile"), indent=2))


if __name__ == "__main__":
    main()
