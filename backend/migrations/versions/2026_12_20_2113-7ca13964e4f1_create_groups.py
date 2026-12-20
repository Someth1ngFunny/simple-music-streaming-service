"""create groups

Revision ID: 7ca13964e4f1
Revises: 1d915cd04167
Create Date: 2026-12-20 21:13:00.943805

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '7ca13964e4f1'
down_revision: Union[str, Sequence[str], None] = '1d915cd04167'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('groups',
    sa.Column('id', sa.Integer(), sa.Identity(always=False), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('name', sa.String(length=200), nullable=False),
    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], name=op.f('fk_groups_user_id_users'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_groups'))
    )
    op.create_index(op.f('ix_groups_user_id'), 'groups', ['user_id'], unique=False)
    op.create_table('group_tracks',
    sa.Column('group_id', sa.Integer(), nullable=False),
    sa.Column('track_id', sa.Integer(), nullable=False),
    sa.Column('position', sa.Integer(), nullable=False),
    sa.Column('added_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['group_id'], ['groups.id'], name=op.f('fk_group_tracks_group_id_groups'), ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['track_id'], ['tracks.id'], name=op.f('fk_group_tracks_track_id_tracks'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('group_id', 'track_id', name=op.f('pk_group_tracks'))
    )
    op.create_index(op.f('ix_group_tracks_track_id'), 'group_tracks', ['track_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_group_tracks_track_id'), table_name='group_tracks')
    op.drop_table('group_tracks')
    op.drop_index(op.f('ix_groups_user_id'), table_name='groups')
    op.drop_table('groups')
