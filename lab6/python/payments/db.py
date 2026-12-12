from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import Numeric, String, Text, create_engine, text
from sqlalchemy.dialects.mssql import DATETIME2
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class PaymentRow(Base):
    __tablename__ = "payments"
    id: Mapped[UUID] = mapped_column(primary_key=True)
    order_id: Mapped[UUID]
    idempotency_key: Mapped[UUID] = mapped_column(unique=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    currency: Mapped[str] = mapped_column(String(3))
    status: Mapped[str] = mapped_column(String(10))
    failure_reason: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DATETIME2)


class IdempotentRequestRow(Base):
    __tablename__ = "idempotent_requests"
    idempotency_key: Mapped[UUID] = mapped_column(primary_key=True)
    request_payload_hash: Mapped[str] = mapped_column(String(64))
    response_body: Mapped[str] = mapped_column(Text)


def init_db(url: str):
    """Create the database if missing, create the tables, return an engine."""
    db = make_url(url)
    with create_engine(db.set(database="master"), isolation_level="AUTOCOMMIT").connect() as c:
        c.execute(text(f"IF DB_ID('{db.database}') IS NULL CREATE DATABASE [{db.database}]"))
    engine = create_engine(db)
    Base.metadata.create_all(engine)
    return engine
