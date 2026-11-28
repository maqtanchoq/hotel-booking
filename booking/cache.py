import json


class CachedSearch:
    def __init__(self, hotel, redis, ttl=30, errors=()):
        self.hotel = hotel
        self.redis = redis
        self.ttl = ttl
        self.errors = errors

    def available(self, stay):
        try:
            generation = self.redis.get("hotel:availability:generation") or b"0"
            if isinstance(generation, bytes):
                generation = generation.decode()
            key = f"hotel:availability:{generation}:{stay.start}:{stay.end}"
            cached = self.redis.get(key)
            if cached is not None:
                return json.loads(cached)
        except self.errors:
            return self.hotel.available(stay)
        rooms = self.hotel.available(stay)
        try:
            self.redis.setex(key, self.ttl, json.dumps(rooms))
        except self.errors:
            pass
        return rooms

    def _invalidate(self):
        try:
            self.redis.incr("hotel:availability:generation")
        except self.errors:
            # A disconnected cache can serve old search results until their TTL.
            pass

    def book(self, guest, room, stay, key=None):
        reservation = self.hotel.book(guest, room, stay, key=key)
        self._invalidate()
        return reservation

    def view(self, booking_id):
        return self.hotel.view(booking_id)

    def cancel(self, booking_id):
        self.hotel.cancel(booking_id)
        self._invalidate()


def add_cache(hotel, url):
    import redis

    client = redis.Redis.from_url(url, socket_timeout=0.25, socket_connect_timeout=0.25)
    return CachedSearch(hotel, client, errors=(redis.RedisError,))
