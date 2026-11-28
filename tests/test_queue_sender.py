from threading import Event
import unittest

from booking.queue_sender import QueuedSender


class QueueSenderTest(unittest.TestCase):
    def test_bounded_backlog_drains_and_counts(self):
        started, release = Event(), Event()
        saved = []

        def deliver(item):
            started.set()
            release.wait(timeout=5)
            saved.append(item)

        sender = QueuedSender(deliver, capacity=1)
        try:
            sender.send("first")
            self.assertTrue(started.wait(timeout=5))
            sender.send("second")
            sender.send("overflow")
            self.assertEqual(2, sender.accepted)
            self.assertEqual(1, sender.rejected)
        finally:
            release.set()
            sender.close()
        self.assertEqual(["first", "second"], saved)
        self.assertEqual(2, sender.sent)
