from uuid import UUID, uuid4


class Reservation:
    """Created only by TicketCategory.reserve."""

    def __init__(self, quantity: int):
        self._id = uuid4()
        self._quantity = quantity

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def quantity(self) -> int:
        return self._quantity
