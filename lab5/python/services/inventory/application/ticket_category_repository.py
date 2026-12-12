from abc import ABC, abstractmethod
from uuid import UUID

from services.inventory.domain.exceptions import TicketCategoryNotFoundException
from services.inventory.domain.ticket_category import TicketCategory


class ITicketCategoryRepository(ABC):
    @abstractmethod
    def get_by_id(self, category_id: UUID, tracked: bool = True) -> TicketCategory | None: ...

    @abstractmethod
    def get_all(self) -> list[TicketCategory]: ...

    @abstractmethod
    def save(self, category: TicketCategory) -> None: ...

    @abstractmethod
    def delete(self, category: TicketCategory) -> None: ...


def get_existing(
    repository: ITicketCategoryRepository, category_id: UUID, tracked: bool = True
) -> TicketCategory:
    category = repository.get_by_id(category_id, tracked)
    if category is None:
        raise TicketCategoryNotFoundException(category_id)
    return category
