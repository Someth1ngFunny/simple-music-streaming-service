import pytest
from pydantic import ValidationError

from app.infrastructure.db.models import ArtistRole
from app.modules.tracks.entity import TrackCreate, TrackUpdate, TrackUploadForm


def test_form_puts_main_artists_first():
    data = TrackUploadForm(name=" Song ", main_artist_ids=[3, 1], featured_artist_ids=[2]).to_create()

    assert data.name == "Song"
    assert [(a.artist_id, a.role) for a in data.artists] == [
        (3, ArtistRole.MAIN),
        (1, ArtistRole.MAIN),
        (2, ArtistRole.FEATURED),
    ]


def test_form_requires_a_main_artist():
    with pytest.raises(ValidationError):
        TrackUploadForm(name="Song", main_artist_ids=[], featured_artist_ids=[1])


def test_form_rejects_artist_in_both_lists():
    with pytest.raises(ValidationError):
        TrackUploadForm(name="Song", main_artist_ids=[1], featured_artist_ids=[1])


def test_create_rejects_only_featured_artists():
    with pytest.raises(ValidationError):
        TrackCreate(name="Song", artists=[{"artist_id": 1, "role": "featured"}])


def test_update_validates_artists_only_when_given():
    assert TrackUpdate(name="New").artists is None
    with pytest.raises(ValidationError):
        TrackUpdate(artists=[{"artist_id": 1}, {"artist_id": 1}])


def test_update_tells_null_from_missing():
    assert "album_id" in TrackUpdate.model_validate({"album_id": None}).model_fields_set
    assert "album_id" not in TrackUpdate.model_validate({}).model_fields_set
