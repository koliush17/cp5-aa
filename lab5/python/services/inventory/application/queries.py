from dataclasses import dataclass
from uuid import UUID

from services.inventory.application.cqrs import IQuery, IQueryHandler
from services.inventory.application.ticket_category_dto import TicketCategoryDto
from services.inventory.application.ticket_category_repository import (
    ITicketCategoryRepository,
    get_existing,
)


@dataclass(frozen=True)
class GetTicketCategoryByIdQuery(IQuery[TicketCategoryDto]):
    category_id: UUID


@dataclass(frozen=True)
class GetAllTicketCategoriesQuery(IQuery[list[TicketCategoryDto]]): ...


class GetTicketCategoryByIdHandler(IQueryHandler[GetTicketCategoryByIdQuery, TicketCategoryDto]):
    def __init__(self, repository: ITicketCategoryRepository):
        self._repository = repository

    def handle(self, query: GetTicketCategoryByIdQuery) -> TicketCategoryDto:
        return TicketCategoryDto.of(get_existing(self._repository, query.category_id, tracked=False))


class GetAllTicketCategoriesHandler(
    IQueryHandler[GetAllTicketCategoriesQuery, list[TicketCategoryDto]]
):
    def __init__(self, repository: ITicketCategoryRepository):
        self._repository = repository

    def handle(self, query: GetAllTicketCategoriesQuery) -> list[TicketCategoryDto]:
        return [TicketCategoryDto.of(category) for category in self._repository.get_all()]
