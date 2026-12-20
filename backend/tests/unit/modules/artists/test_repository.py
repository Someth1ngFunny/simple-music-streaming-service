from unittest.mock import MagicMock

from sqlalchemy.dialects import postgresql

from app.modules.artists.repository import ArtistRepository


async def test_search_escapes_like_wildcards(session):
    session.scalars.return_value = MagicMock(all=MagicMock(return_value=[]))
    repository = ArtistRepository(session)

    await repository.list("50%_off", limit=10, offset=0)

    query = session.scalars.await_args.args[0]
    sql = str(query.compile(dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}))
    assert "ILIKE" in sql
    assert "/_off" in sql
    assert "ESCAPE '/'" in sql
