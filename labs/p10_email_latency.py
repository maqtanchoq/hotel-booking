from datetime import date
from statistics import median
from time import perf_counter, sleep

from booking.queue_sender import QueuedSender
from hotel import Hotel, Stay


def delivery(_):
    sleep(0.05)


def measure(sender):
    hotel = Hotel(sender=sender)
    samples = []
    for day in range(1, 11):
        start = perf_counter()
        hotel.book("Test guest", "R7", Stay(date(2026, 11, day), date(2026, 11, day + 1)))
        samples.append((perf_counter() - start) * 1000)
    return median(samples)


class SynchronousSender:
    send = staticmethod(delivery)


if __name__ == "__main__":
    print(f"synchronous median: {measure(SynchronousSender()):.3f} ms")
    sender = QueuedSender(delivery)
    try:
        print(f"queued median: {measure(sender):.3f} ms")
    finally:
        sender.close()
    print(f"queued sent={sender.sent} rejected={sender.rejected} failed={sender.failed}")
