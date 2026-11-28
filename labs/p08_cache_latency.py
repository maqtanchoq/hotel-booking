from datetime import date
from statistics import median, quantiles
from time import perf_counter
import os

from booking.cache import add_cache
from booking.postgres import PostgresStore
from hotel import Hotel, Stay


def measure(search, dates, count=50):
    samples = []
    for _ in range(count):
        started = perf_counter()
        search(dates)
        samples.append((perf_counter() - started) * 1000)
    return median(samples), quantiles(samples, n=100)[94]


if __name__ == "__main__":
    hotel = Hotel(store=PostgresStore(os.environ["DATABASE_URL"]))
    cache = add_cache(hotel, os.environ["REDIS_URL"])
    dates = Stay(date(2026, 11, 20), date(2026, 11, 22))
    assert cache.redis.ping()
    assert cache.available(dates) == hotel.available(dates)
    for name, search in (("PostgreSQL", hotel.available), ("warm Redis", cache.available)):
        middle, p95 = measure(search, dates)
        print(f"{name}: median={middle:.3f} ms, p95={p95:.3f} ms")
