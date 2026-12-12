from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel

from services.inventory.application.commands import (
    CreateTicketCategoryCommand,
    CreateTicketCategoryHandler,
    DeleteTicketCategoryCommand,
    DeleteTicketCategoryHandler,
    ReserveTicketsCommand,
    ReserveTicketsHandler,
)
from services.inventory.application.queries import (
    GetAllTicketCategoriesHandler,
    GetAllTicketCategoriesQuery,
    GetTicketCategoryByIdHandler,
    GetTicketCategoryByIdQuery,
)
from services.inventory.application.ticket_category_dto import TicketCategoryDto
from services.inventory.application.ticket_category_repository import ITicketCategoryRepository
from services.inventory.presentation.dependencies import get_repository

router = APIRouter(prefix="/api/ticket-categories", tags=["TicketCategories"])

# scope="function" closes the database session before the response is sent.
Repository = Annotated[ITicketCategoryRepository, Depends(get_repository, scope="function")]


class CreateCategoryRequest(BaseModel):
    name: str
    capacity: int


class ReserveRequest(BaseModel):
    quantity: int


# The endpoints are `async` and never await, so within one process the database work
# of requests never overlaps (in-memory SQLite shares one connection). Across several
# processes on SQL Server, the repository's row lock prevents overselling.
@router.post("", status_code=201)
async def create(
    request: CreateCategoryRequest, repository: Repository, response: Response
) -> TicketCategoryDto:
    category = CreateTicketCategoryHandler(repository).handle(
        CreateTicketCategoryCommand(request.name, request.capacity)
    )
    response.headers["Location"] = f"{router.prefix}/{category.id}"
    return category


@router.get("")
async def get_all(repository: Repository) -> list[TicketCategoryDto]:
    return GetAllTicketCategoriesHandler(repository).handle(GetAllTicketCategoriesQuery())


@router.get("/{category_id}")
async def get(category_id: UUID, repository: Repository) -> TicketCategoryDto:
    return GetTicketCategoryByIdHandler(repository).handle(GetTicketCategoryByIdQuery(category_id))


@router.post("/{category_id}/reservations", status_code=201)
async def reserve(
    category_id: UUID, request: ReserveRequest, repository: Repository, response: Response
) -> dict[str, UUID]:
    reservation_id = ReserveTicketsHandler(repository).handle(
        ReserveTicketsCommand(category_id, request.quantity)
    )
    response.headers["Location"] = f"{router.prefix}/{category_id}/reservations/{reservation_id}"
    return {"reservationId": reservation_id}


@router.delete("/{category_id}", status_code=204)
async def delete(category_id: UUID, repository: Repository) -> None:
    DeleteTicketCategoryHandler(repository).handle(DeleteTicketCategoryCommand(category_id))
