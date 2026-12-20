"""add image files

Revision ID: 2da2291ee486
Revises: c2d1a815074b
Create Date: 2026-12-20 22:38:34.408146

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '2da2291ee486'
down_revision: Union[str, Sequence[str], None] = 'c2d1a815074b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column('albums', 'cover_file_id', new_column_name='image_file_id')
    op.execute("ALTER TABLE albums RENAME CONSTRAINT fk_albums_cover_file_id_files TO fk_albums_image_file_id_files")

    op.add_column('artists', sa.Column('image_file_id', sa.Integer(), nullable=True))
    op.create_foreign_key(op.f('fk_artists_image_file_id_files'), 'artists', 'files', ['image_file_id'], ['id'], ondelete='SET NULL')
    op.add_column('tracks', sa.Column('image_file_id', sa.Integer(), nullable=True))
    op.create_foreign_key(op.f('fk_tracks_image_file_id_files'), 'tracks', 'files', ['image_file_id'], ['id'], ondelete='SET NULL')


def downgrade() -> None:
    op.drop_constraint(op.f('fk_tracks_image_file_id_files'), 'tracks', type_='foreignkey')
    op.drop_column('tracks', 'image_file_id')
    op.drop_constraint(op.f('fk_artists_image_file_id_files'), 'artists', type_='foreignkey')
    op.drop_column('artists', 'image_file_id')

    op.execute("ALTER TABLE albums RENAME CONSTRAINT fk_albums_image_file_id_files TO fk_albums_cover_file_id_files")
    op.alter_column('albums', 'image_file_id', new_column_name='cover_file_id')
