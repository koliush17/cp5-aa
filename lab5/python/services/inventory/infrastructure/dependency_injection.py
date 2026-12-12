from collections.abc import Callable, Generator
from contextlib import AbstractContextManager, contextmanager

from services.inventory.application.ticket_category_repository import ITicketCategoryRepository
from services.inventory.infrastructure.persistence.inventory_db_context import (
    create_session_factory,
)
from services.inventory.infrastructure.persistence.repositories.sql_ticket_category_repository import (
    SqlTicketCategoryRepository,
)
from services.inventory.infrastructure.persistence.seeders.inventory_data_seeder import (
    InventoryDataSeeder,
)

RepositoryScope = Callable[[], AbstractContextManager[ITicketCategoryRepository]]


def add_infrastructure(configuration: dict) -> tuple[RepositoryScope, Callable[[], None]]:
    """Returns a per-request repository scope and the database seeder."""
    session_factory = create_session_factory(
        configuration["Persistence"]["UseInMemoryDatabase"],
        configuration["ConnectionStrings"]["InventoryDb"],
    )

    @contextmanager
    def repository_scope() -> Generator[ITicketCategoryRepository]:
        # One session and repository per request (EF Core's AddScoped).
        with session_factory() as session:
            yield SqlTicketCategoryRepository(session)

    def seed_database() -> None:
        with session_factory() as session:
            InventoryDataSeeder(session).seed()

    return repository_scope, seed_database
