"""add user role

Revision ID: f6f6e9effa42
Revises: f78f669e55a9
Create Date: 2026-12-20 19:30:47.069165

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'f6f6e9effa42'
down_revision: Union[str, Sequence[str], None] = 'f78f669e55a9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


user_role = sa.Enum('user', 'admin', name='user_role')


def upgrade() -> None:
    user_role.create(op.get_bind())
    op.add_column('users', sa.Column('role', user_role, server_default='user', nullable=False))


def downgrade() -> None:
    op.drop_column('users', 'role')
    user_role.drop(op.get_bind())
