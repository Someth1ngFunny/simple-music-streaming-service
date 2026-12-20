"""case-insensitive genre names

Revision ID: 1d915cd04167
Revises: f98ef6cc907c
Create Date: 2026-12-20 20:27:08.834757

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '1d915cd04167'
down_revision: Union[str, Sequence[str], None] = 'f98ef6cc907c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint(op.f('uq_genres_name'), 'genres', type_='unique')
    op.create_index('uq_genres_lower_name', 'genres', [sa.literal_column('lower(name)')], unique=True)


def downgrade() -> None:
    op.drop_index('uq_genres_lower_name', table_name='genres')
    op.create_unique_constraint(op.f('uq_genres_name'), 'genres', ['name'], postgresql_nulls_not_distinct=False)
