"""create files table

Revision ID: f78f669e55a9
Revises: ac36d09fb0be
Create Date: 2026-12-20 18:57:20.501141

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'f78f669e55a9'
down_revision: Union[str, Sequence[str], None] = 'ac36d09fb0be'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('files',
    sa.Column('id', sa.Integer(), sa.Identity(always=False), nullable=False),
    sa.Column('bucket', sa.String(length=63), nullable=False),
    sa.Column('key', sa.String(length=1024), nullable=False),
    sa.Column('content_type', sa.String(length=255), nullable=False),
    sa.Column('size_bytes', sa.BigInteger(), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.CheckConstraint('size_bytes >= 0', name=op.f('ck_files_size_bytes_non_negative')),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_files')),
    sa.UniqueConstraint('bucket', 'key', name=op.f('uq_files_bucket_key'))
    )


def downgrade() -> None:
    op.drop_table('files')
