from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

# Importing the configuration applies the mapping.
from services.inventory.infrastructure.persistence.configurations import (
    ticket_category_configuration,  # noqa: F401
)


def create_session_factory(use_in_memory: bool, connection_string: str) -> sessionmaker[Session]:
    if use_in_memory:
        # In-memory SQLite lives in one connection, so every session shares it.
        # SQLite has no schemas, so "inventory" is dropped from table names.
        engine = create_engine(
            "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
        ).execution_options(schema_translate_map={"inventory": None})
    else:
        engine = create_engine(connection_string)
    # Keep loaded values after commit, as EF Core does.
    return sessionmaker(engine, expire_on_commit=False)
