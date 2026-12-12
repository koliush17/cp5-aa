import os
from collections.abc import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from services.inventory.domain.exceptions import DomainException, TicketCategoryNotFoundException
from services.inventory.presentation import ticket_categories_controller
from services.inventory.presentation.dependencies import seed_database


async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    if os.getenv("ENVIRONMENT", "Development") == "Development":
        seed_database()
    yield


app = FastAPI(title="TicketingPlatform.Inventory", lifespan=lifespan)
app.include_router(ticket_categories_controller.router)


@app.exception_handler(DomainException)
async def handle_domain_exception(request: Request, error: DomainException) -> JSONResponse:
    status = 404 if isinstance(error, TicketCategoryNotFoundException) else 422
    return JSONResponse({"code": error.code, "message": error.message}, status_code=status)
