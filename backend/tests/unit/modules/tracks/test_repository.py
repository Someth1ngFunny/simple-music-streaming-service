from sqlalchemy import select
from sqlalchemy.dialects import postgresql

from app.infrastructure.db.models import Track
from app.modules.tracks.repository import _filter_by_genres
from app.modules.tracks.types import GenreMatch


def compile_sql(query) -> str:
    return str(query.compile(dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}))


def test_any_match_uses_exists():
    sql = compile_sql(_filter_by_genres(select(Track.id), frozenset({1, 2}), GenreMatch.ANY))

    assert "EXISTS" in sql
    assert "track_genres.genre_id IN (1, 2)" in sql


def test_all_match_counts_genres():
    sql = compile_sql(_filter_by_genres(select(Track.id), frozenset({1, 2, 3}), GenreMatch.ALL))

    assert "GROUP BY track_genres.track_id" in sql
    assert "HAVING count(*) = 3" in sql
