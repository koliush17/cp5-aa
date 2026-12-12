"""InitialInventory"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA inventory")
    op.create_table(
        "TicketCategories",
        sa.Column("Id", sa.Uuid(), nullable=False),
        sa.Column("Name", sa.Unicode(200), nullable=False),
        sa.Column("Capacity", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("Id", name="PK_TicketCategories"),
        schema="inventory",
    )
    op.create_table(
        "Reservations",
        sa.Column("TicketCategoryId", sa.Uuid(), nullable=False),
        sa.Column("Id", sa.Uuid(), nullable=False),
        sa.Column("Quantity", sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint("TicketCategoryId", "Id", name="PK_Reservations"),
        sa.ForeignKeyConstraint(
            ["TicketCategoryId"],
            ["inventory.TicketCategories.Id"],
            name="FK_Reservations_TicketCategories_TicketCategoryId",
            ondelete="CASCADE",
        ),
        schema="inventory",
    )


def downgrade() -> None:
    op.drop_table("Reservations", schema="inventory")
    op.drop_table("TicketCategories", schema="inventory")
    op.execute("DROP SCHEMA inventory")
