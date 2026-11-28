from typing import Protocol


class NotificationSender(Protocol):
    def send(self, booking) -> None: ...


class SilentSender:
    def send(self, booking):
        pass
