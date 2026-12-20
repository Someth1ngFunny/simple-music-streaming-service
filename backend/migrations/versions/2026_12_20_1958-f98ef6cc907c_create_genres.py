"""create genres

Revision ID: f98ef6cc907c
Revises: a43efa9927cd
Create Date: 2026-12-20 19:58:21.464408

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'f98ef6cc907c'
down_revision: Union[str, Sequence[str], None] = 'a43efa9927cd'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table('genres',
    sa.Column('id', sa.Integer(), sa.Identity(always=False), nullable=False),
    sa.Column('name', sa.String(length=50), nullable=False),
    sa.PrimaryKeyConstraint('id', name=op.f('pk_genres')),
    sa.UniqueConstraint('name', name=op.f('uq_genres_name'))
    )
    op.create_table('track_genres',
    sa.Column('track_id', sa.Integer(), nullable=False),
    sa.Column('genre_id', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['genre_id'], ['genres.id'], name=op.f('fk_track_genres_genre_id_genres'), ondelete='RESTRICT'),
    sa.ForeignKeyConstraint(['track_id'], ['tracks.id'], name=op.f('fk_track_genres_track_id_tracks'), ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('track_id', 'genre_id', name=op.f('pk_track_genres'))
    )
    op.create_index(op.f('ix_track_genres_genre_id'), 'track_genres', ['genre_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_track_genres_genre_id'), table_name='track_genres')
    op.drop_table('track_genres')
    op.drop_table('genres')
