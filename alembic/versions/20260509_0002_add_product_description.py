"""add product description

Revision ID: 20260509_0002
Revises: 20260509_0001
Create Date: 2026-05-09
"""

from alembic import op
import sqlalchemy as sa


revision = "20260509_0002"
down_revision = "20260509_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("products") as batch_op:
        batch_op.add_column(sa.Column("description", sa.String(length=500), nullable=True))

    op.execute("UPDATE products SET description = 'Seed product from initial migration'")

    with op.batch_alter_table("products") as batch_op:
        batch_op.alter_column("description", existing_type=sa.String(length=500), nullable=False)


def downgrade() -> None:
    with op.batch_alter_table("products") as batch_op:
        batch_op.drop_column("description")
