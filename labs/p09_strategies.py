"""Compare conflict controls against an isolated PostgreSQL schema."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from threading import Barrier, Lock
from uuid import uuid4
import os

import psycopg
from psycopg import sql
from psycopg.errors import ExclusionViolation


def compare(dsn, strategy):
    schema = sql.Identifier("p09_" + uuid4().hex)
    gate, local = Barrier(2), Lock()
    with psycopg.connect(dsn, autocommit=True) as admin:
        admin.execute(sql.SQL("CREATE SCHEMA {}").format(schema))
        try:
            admin.execute(sql.SQL("SET search_path TO {}, public").format(schema))
            admin.execute("CREATE TABLE rooms (id text PRIMARY KEY, version int NOT NULL)")
            admin.execute("INSERT INTO rooms VALUES ('R7', 0)")
            admin.execute("CREATE TABLE bookings (guest text NOT NULL, stay daterange NOT NULL)")
            if strategy == "exclusion":
                admin.execute("ALTER TABLE bookings ADD EXCLUDE USING gist (stay WITH &&)")

            def attempt(guest):
                gate.wait(timeout=5)
                with local if strategy == "local" else nullcontext():
                    try:
                        with psycopg.connect(dsn) as conn:
                            conn.execute(sql.SQL("SET LOCAL search_path TO {}, public").format(schema))
                            if strategy in ("row_lock", "optimistic"):
                                query = "SELECT version FROM rooms WHERE id = 'R7'"
                                if strategy == "row_lock":
                                    query += " FOR UPDATE"
                                version = conn.execute(query).fetchone()[0]
                            overlap = conn.execute(
                                "SELECT 1 FROM bookings WHERE stay && daterange('2026-11-12', '2026-11-14')"
                            ).fetchone()
                            if strategy in ("unprotected", "optimistic"):
                                gate.wait(timeout=5)
                            if overlap:
                                return "Unavailable"
                            if strategy == "optimistic":
                                updated = conn.execute(
                                    "UPDATE rooms SET version = version + 1 WHERE id = 'R7' AND version = %s",
                                    (version,),
                                )
                                if updated.rowcount == 0:
                                    return "VersionConflict"
                            if strategy == "exclusion":
                                # Avoid simultaneous index deadlock; the constraint still checks both rows.
                                conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                                             (schema.as_string(conn),))
                            conn.execute("INSERT INTO bookings VALUES (%s, daterange('2026-11-12', '2026-11-14'))",
                                         (guest,))
                            return "Accepted"
                    except ExclusionViolation:
                        return "Unavailable"

            with ThreadPoolExecutor(max_workers=2) as pool:
                outcomes = sorted(pool.map(attempt, ("Maya", "Omar")))
            count = admin.execute("SELECT count(*) FROM bookings").fetchone()[0]
            assert count == (2 if strategy == "unprotected" else 1), (strategy, outcomes, count)
            return outcomes, count
        finally:
            admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(schema))


if __name__ == "__main__":
    for strategy in ("unprotected", "local", "row_lock", "optimistic", "exclusion"):
        result, count = compare(os.environ["DATABASE_URL"], strategy)
        print(f"{strategy}: {result}, stored={count}")
