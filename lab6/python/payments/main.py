import os
from contextlib import asynccontextmanager
from http import HTTPStatus
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, Header, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from redis import Redis
from scalar_fastapi import add_scalar_reference
from sqlalchemy.orm import Session, sessionmaker

from payments import handlers
from payments.contracts import ChargePaymentRequest, PaymentDto
from payments.db import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.sessions = sessionmaker(init_db(os.environ["PAYMENTS_DB_URL"]), expire_on_commit=False)
    app.state.redis = Redis.from_url(os.environ["REDIS_URL"], decode_responses=True)
    yield


app = FastAPI(title="Event Ticketing Platform - Payments API", version="1.0.0", lifespan=lifespan)
add_scalar_reference(app, route="/scalar/v1")


def get_session(request: Request):
    with request.app.state.sessions() as session:
        yield session


def problem(request: Request, status: int, code: str, detail: str, **extra) -> JSONResponse:
    body = {"type": f"https://ticketing.local/errors/{code}", "title": HTTPStatus(status).phrase, "status": status,
            "detail": detail, "instance": request.url.path, "errorCode": code, "traceId": uuid4().hex, **extra}
    return JSONResponse(body, status, media_type="application/problem+json")


@app.exception_handler(handlers.ApiError)
async def api_error(request: Request, e: handlers.ApiError):
    return problem(request, e.status, e.code, e.detail)


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, e: RequestValidationError):
    errors: dict[str, list[str]] = {}
    for err in e.errors():
        errors.setdefault(".".join(str(p) for p in err["loc"][1:]), []).append(err["msg"])
    return problem(request, 400, "validation.contract_violation", "The request does not match the contract.",
                   errors=errors)


@app.post("/api/v1/payments", operation_id="chargePayment", response_model=PaymentDto)
def charge_payment(req: ChargePaymentRequest, idempotency_key: UUID = Header(alias="Idempotency-Key"),
                   s: Session = Depends(get_session)):
    body, replayed = handlers.charge_payment(s, idempotency_key, req)
    return JSONResponse(body, headers={"Idempotent-Replayed": "true"} if replayed else None)


@app.get("/api/v1/payments", operation_id="findPaymentByIdempotencyKey", response_model=PaymentDto)
def find_payment_by_key(idempotencyKey: UUID, s: Session = Depends(get_session)):
    return handlers.find_payment_by_key(s, idempotencyKey)


@app.get("/api/v1/payments/{paymentId}", operation_id="getPayment", response_model=PaymentDto)
def get_payment(paymentId: UUID, request: Request, s: Session = Depends(get_session)):
    return handlers.get_payment(s, request.app.state.redis, paymentId)
