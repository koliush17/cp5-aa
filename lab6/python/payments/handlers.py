import hashlib
import json
from datetime import UTC, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from redis import Redis
from sqlalchemy import select
from sqlalchemy.orm import Session

from payments.contracts import ChargePaymentRequest, PaymentDto
from payments.db import IdempotentRequestRow, PaymentRow


class ApiError(Exception):
    def __init__(self, status: int, code: str, detail: str):
        self.status, self.code, self.detail = status, code, detail


def _body(p: PaymentRow) -> dict:
    return PaymentDto(paymentId=p.id, orderId=p.order_id, amount=f"{p.amount:.2f}", currency=p.currency,
                      status=p.status, failureReason=p.failure_reason,
                      createdAtUtc=p.created_at.replace(tzinfo=UTC)).model_dump(mode="json")


def _not_found() -> ApiError:
    return ApiError(404, "payments.payment_not_found", "No payment found.")


def charge_payment(s: Session, key: UUID, req: ChargePaymentRequest) -> tuple[dict, bool]:
    """Returns (response body, replayed)."""
    payload_hash = hashlib.sha256(req.model_dump_json().encode()).hexdigest()
    if record := s.get(IdempotentRequestRow, key):
        if record.request_payload_hash != payload_hash:
            raise ApiError(422, "idempotency.payload_mismatch", "The key was used with a different request.")
        return json.loads(record.response_body), True
    declined = req.paymentMethodToken == "tok_declined"  # gateway simulator
    now = datetime.now(UTC).replace(tzinfo=None)
    payment = PaymentRow(id=uuid4(), order_id=req.orderId, idempotency_key=key, amount=Decimal(req.amount),
                         currency=req.currency, status="Declined" if declined else "Succeeded",
                         failure_reason="card_declined" if declined else None,
                         created_at=now.replace(microsecond=now.microsecond // 1000 * 1000))  # pymssql sends ms
    body = _body(payment)
    s.add_all([payment, IdempotentRequestRow(idempotency_key=key, request_payload_hash=payload_hash,
                                             response_body=json.dumps(body))])
    s.commit()
    return body, False


def get_payment(s: Session, cache: Redis, payment_id: UUID) -> dict:
    cache_key = f"payments:payment:{payment_id}"
    if cached := cache.get(cache_key):
        return json.loads(cached)
    if (payment := s.get(PaymentRow, payment_id)) is None:
        raise _not_found()
    body = _body(payment)
    cache.set(cache_key, json.dumps(body), ex=60)
    return body


def find_payment_by_key(s: Session, key: UUID) -> dict:
    if (payment := s.scalars(select(PaymentRow).where(PaymentRow.idempotency_key == key)).first()) is None:
        raise _not_found()
    return _body(payment)
