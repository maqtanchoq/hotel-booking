from random import uniform
from time import sleep


def retry_booking(send, payload, key, attempts=3, request_timeout=1, pause=sleep):
    if not key or attempts < 1 or request_timeout <= 0:
        raise ValueError("A key, a positive attempt limit, and a positive timeout are required")
    for attempt in range(attempts):
        try:
            status, reply = send(payload, key, request_timeout)
        except (TimeoutError, ConnectionError):
            if attempt + 1 == attempts:
                raise
        else:
            if status not in (502, 503, 504) or attempt + 1 == attempts:
                return status, reply
        pause(uniform(0, min(0.5, 0.05 * 2 ** attempt)))
