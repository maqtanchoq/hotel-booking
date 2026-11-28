from queue import Full, Queue
from threading import Lock, Thread


class QueuedSender:
    def __init__(self, handler, capacity=32):
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self._handler = handler
        self._queue = Queue(maxsize=capacity)
        self._lock = Lock()
        self._closed = False
        self.accepted = self.rejected = self.sent = self.failed = 0
        self._worker = Thread(target=self._work, name="booking-email")
        self._worker.start()

    def send(self, booking):
        with self._lock:
            if self._closed:
                self.rejected += 1
                return
            try:
                self._queue.put_nowait(booking)
                self.accepted += 1
            except Full:
                self.rejected += 1

    def _work(self):
        while True:
            booking = self._queue.get()
            try:
                if booking is None:
                    return
                self._handler(booking)
                with self._lock:
                    self.sent += 1
            except Exception:
                with self._lock:
                    self.failed += 1
            finally:
                self._queue.task_done()

    def close(self):
        with self._lock:
            signal = not self._closed
            self._closed = True
        if signal:
            self._queue.put(None)
        self._worker.join()
