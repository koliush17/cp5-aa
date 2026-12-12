from dataclasses import dataclass
from uuid import UUID

from services.inventory.application.cqrs import ICommand, ICommandHandler
from services.inventory.application.ticket_category_dto import TicketCategoryDto
from services.inventory.application.ticket_category_repository import (
    ITicketCategoryRepository,
    get_existing,
)
from services.inventory.domain.ticket_category import TicketCategory


@dataclass(frozen=True)
class CreateTicketCategoryCommand(ICommand[TicketCategoryDto]):
    name: str
    capacity: int


@dataclass(frozen=True)
class ReserveTicketsCommand(ICommand[UUID]):
    category_id: UUID
    quantity: int


@dataclass(frozen=True)
class DeleteTicketCategoryCommand(ICommand[None]):
    category_id: UUID


class CreateTicketCategoryHandler(ICommandHandler[CreateTicketCategoryCommand, TicketCategoryDto]):
    def __init__(self, repository: ITicketCategoryRepository):
        self._repository = repository

    def handle(self, command: CreateTicketCategoryCommand) -> TicketCategoryDto:
        category = TicketCategory(command.name, command.capacity)
        self._repository.save(category)
        return TicketCategoryDto.of(category)


class ReserveTicketsHandler(ICommandHandler[ReserveTicketsCommand, UUID]):
    def __init__(self, repository: ITicketCategoryRepository):
        self._repository = repository

    def handle(self, command: ReserveTicketsCommand) -> UUID:
        category = get_existing(self._repository, command.category_id)
        reservation_id = category.reserve(command.quantity)
        self._repository.save(category)
        return reservation_id


class DeleteTicketCategoryHandler(ICommandHandler[DeleteTicketCategoryCommand, None]):
    def __init__(self, repository: ITicketCategoryRepository):
        self._repository = repository

    def handle(self, command: DeleteTicketCategoryCommand) -> None:
        category = get_existing(self._repository, command.category_id)
        category.ensure_deletable()
        self._repository.delete(category)
