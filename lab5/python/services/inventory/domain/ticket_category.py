from uuid import UUID, uuid4

from services.inventory.domain.exceptions import (
    CategoryHasReservationsException,
    InsufficientCapacityException,
    InvalidQuantityException,
)
from services.inventory.domain.reservation import Reservation


class TicketCategory:
    # State is private and exposed through read-only properties.

    def __init__(self, name: str, capacity: int):
        if capacity <= 0:
            raise InvalidQuantityException(capacity)

        self._id = uuid4()
        self._name = name
        self._capacity = capacity
        self._reservations: list[Reservation] = []

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def reservations(self) -> tuple[Reservation, ...]:
        return tuple(self._reservations)

    @property
    def reserved(self) -> int:
        return sum(reservation.quantity for reservation in self._reservations)

    @property
    def available(self) -> int:
        return self.capacity - self.reserved

    def reserve(self, quantity: int) -> UUID:
        if quantity <= 0:
            raise InvalidQuantityException(quantity)
        if quantity > self.available:
            raise InsufficientCapacityException(quantity, self.available)

        reservation = Reservation(quantity)
        self._reservations.append(reservation)
        return reservation.id

    def ensure_deletable(self) -> None:
        if self._reservations:
            raise CategoryHasReservationsException(self.id)
