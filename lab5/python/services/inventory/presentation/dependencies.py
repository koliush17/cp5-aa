import json
from collections.abc import AsyncGenerator
from pathlib import Path

from services.inventory.application.ticket_category_repository import ITicketCategoryRepository
from services.inventory.infrastructure.dependency_injection import add_infrastructure

configuration = json.loads((Path(__file__).parent / "appsettings.Development.json").read_text())
repository_scope, seed_database = add_infrastructure(configuration)


# `async` keeps the session on the same thread as the endpoint that uses it.
async def get_repository() -> AsyncGenerator[ITicketCategoryRepository]:
    with repository_scope() as repository:
        yield repository
