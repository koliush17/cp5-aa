from datetime import datetime
from enum import StrEnum
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints


class PaymentStatus(StrEnum):
    Pending = "Pending"
    Succeeded = "Succeeded"
    Declined = "Declined"
    Failed = "Failed"


class ChargePaymentRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    orderId: UUID
    amount: Annotated[str, StringConstraints(pattern=r"^(0|[1-9][0-9]{0,9})\.[0-9]{2}$", max_length=13)]
    currency: Annotated[str, StringConstraints(pattern=r"^[A-Z]{3}$")]
    paymentMethodToken: Literal["tok_success", "tok_declined", "tok_error", "tok_timeout", "tok_flaky"]


class PaymentDto(BaseModel):
    paymentId: UUID
    orderId: UUID
    amount: str
    currency: str
    status: PaymentStatus
    failureReason: str | None
    createdAtUtc: datetime
