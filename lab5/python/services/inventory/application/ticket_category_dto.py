from dataclasses import dataclass
from uuid import UUID

from services.inventory.domain.ticket_category import TicketCategory


@dataclass(frozen=True)
class TicketCategoryDto:
    id: UUID
    name: str
    capacity: int
    reserved: int
    available: int

    @staticmethod
    def of(category: TicketCategory) -> "TicketCategoryDto":
        return TicketCategoryDto(
            category.id, category.name, category.capacity, category.reserved, category.available
        )
