from dataclasses import dataclass

from services.inventory.domain.exceptions import InvalidQuantityException


@dataclass(frozen=True)
class Quantity:
    value: int

    def __post_init__(self):
        if self.value < 0:
            raise InvalidQuantityException(self.value)
