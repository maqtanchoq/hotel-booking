class RoomCatalog:
    def __init__(self, rooms):
        self._rooms = tuple(rooms)

    def list_bookable(self):
        return self._rooms
