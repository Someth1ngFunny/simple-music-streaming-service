"""rename groups to playlists

Revision ID: c2d1a815074b
Revises: 7ca13964e4f1
Create Date: 2026-12-20 21:22:48.994357

"""
from typing import Sequence, Union

from alembic import op


revision: str = 'c2d1a815074b'
down_revision: Union[str, Sequence[str], None] = '7ca13964e4f1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE groups RENAME TO playlists")
    op.execute("ALTER SEQUENCE groups_id_seq RENAME TO playlists_id_seq")
    op.execute("ALTER TABLE playlists RENAME CONSTRAINT pk_groups TO pk_playlists")
    op.execute("ALTER TABLE playlists RENAME CONSTRAINT fk_groups_user_id_users TO fk_playlists_user_id_users")
    op.execute("ALTER INDEX ix_groups_user_id RENAME TO ix_playlists_user_id")

    op.execute("ALTER TABLE group_tracks RENAME TO playlist_tracks")
    op.execute("ALTER TABLE playlist_tracks RENAME COLUMN group_id TO playlist_id")
    op.execute("ALTER TABLE playlist_tracks RENAME CONSTRAINT pk_group_tracks TO pk_playlist_tracks")
    op.execute("ALTER TABLE playlist_tracks RENAME CONSTRAINT fk_group_tracks_group_id_groups TO fk_playlist_tracks_playlist_id_playlists")
    op.execute("ALTER TABLE playlist_tracks RENAME CONSTRAINT fk_group_tracks_track_id_tracks TO fk_playlist_tracks_track_id_tracks")
    op.execute("ALTER INDEX ix_group_tracks_track_id RENAME TO ix_playlist_tracks_track_id")


def downgrade() -> None:
    op.execute("ALTER INDEX ix_playlist_tracks_track_id RENAME TO ix_group_tracks_track_id")
    op.execute("ALTER TABLE playlist_tracks RENAME CONSTRAINT fk_playlist_tracks_track_id_tracks TO fk_group_tracks_track_id_tracks")
    op.execute("ALTER TABLE playlist_tracks RENAME CONSTRAINT fk_playlist_tracks_playlist_id_playlists TO fk_group_tracks_group_id_groups")
    op.execute("ALTER TABLE playlist_tracks RENAME CONSTRAINT pk_playlist_tracks TO pk_group_tracks")
    op.execute("ALTER TABLE playlist_tracks RENAME COLUMN playlist_id TO group_id")
    op.execute("ALTER TABLE playlist_tracks RENAME TO group_tracks")

    op.execute("ALTER INDEX ix_playlists_user_id RENAME TO ix_groups_user_id")
    op.execute("ALTER TABLE playlists RENAME CONSTRAINT fk_playlists_user_id_users TO fk_groups_user_id_users")
    op.execute("ALTER TABLE playlists RENAME CONSTRAINT pk_playlists TO pk_groups")
    op.execute("ALTER SEQUENCE playlists_id_seq RENAME TO groups_id_seq")
    op.execute("ALTER TABLE playlists RENAME TO groups")
