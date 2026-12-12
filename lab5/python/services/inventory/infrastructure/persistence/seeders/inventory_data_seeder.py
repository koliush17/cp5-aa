from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, create_engine, select, text
from sqlalchemy.orm import Session

from services.inventory.domain.ticket_category import TicketCategory
from services.inventory.infrastructure.persistence.configurations.ticket_category_configuration import (
    metadata,
)

MIGRATIONS = Path(__file__).parent.parent / "migrations"


def _migrate(engine: Engine) -> None:
    # Unlike EF Core's MigrateAsync, Alembic does not create the database itself.
    master = create_engine(engine.url.set(database="master"), isolation_level="AUTOCOMMIT")
    name = engine.url.database
    with master.connect() as connection:
        if connection.scalar(text("SELECT DB_ID(:name)"), {"name": name}) is None:
            connection.exec_driver_sql(f"CREATE DATABASE [{name}]")

    config = Config()
    config.set_main_option("script_location", str(MIGRATIONS))
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, "head")


class InventoryDataSeeder:
    def __init__(self, session: Session):
        self._session = session

    def seed(self) -> None:
        engine = self._session.get_bind()
        if engine.dialect.name == "sqlite":
            metadata.create_all(engine)
        else:
            _migrate(engine)

        if self._session.scalars(select(TicketCategory).limit(1)).first() is not None:
            return

        vip = TicketCategory("VIP", 100)
        vip.reserve(10)
        backstage = TicketCategory("Backstage", 2)

        self._session.add_all([vip, backstage])
        self._session.commit()
