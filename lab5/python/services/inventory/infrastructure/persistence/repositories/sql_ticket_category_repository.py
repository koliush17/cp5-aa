from typing import final
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from services.inventory.application.ticket_category_repository import ITicketCategoryRepository
from services.inventory.domain.ticket_category import TicketCategory
from services.inventory.infrastructure.persistence.configurations.ticket_category_configuration import (
    ticket_categories,
)


@final
class SqlTicketCategoryRepository(ITicketCategoryRepository):
    def __init__(self, session: Session):
        self._session = session

    def get_by_id(self, category_id: UUID, tracked: bool = True) -> TicketCategory | None:
        if not tracked:
            # Read-only: no row lock, and the object is detached (EF Core's AsNoTracking).
            category = self._session.get(
                TicketCategory, category_id, options=[selectinload(TicketCategory._reservations)]
            )
            if category is not None:
                self._session.expunge(category)
            return category
        # Lock the category row until the session commits or closes, so no other request
        # or server process can change it between the availability check and the save.
        # The hint applies to SQL Server only; SQLite ignores it.
        self._session.execute(
            select(ticket_categories.c.Id)
            .where(ticket_categories.c.Id == category_id)
            .with_hint(ticket_categories, "WITH (UPDLOCK)", "mssql")
        )
        # Tracked by the session, so changes are saved on commit.
        # selectinload fetches the reservations too (EF Core's Include).
        return self._session.get(
            TicketCategory, category_id, options=[selectinload(TicketCategory._reservations)]
        )

    def get_all(self) -> list[TicketCategory]:
        query = select(TicketCategory).options(selectinload(TicketCategory._reservations))
        categories = list(self._session.scalars(query))
        # Read-only list: stop tracking the objects (EF Core's AsNoTracking).
        for category in categories:
            self._session.expunge(category)
        return categories

    def save(self, category: TicketCategory) -> None:
        self._session.add(category)
        self._session.commit()

    def delete(self, category: TicketCategory) -> None:
        self._session.delete(category)
        self._session.commit()
