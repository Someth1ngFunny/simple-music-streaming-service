from pydantic import BaseModel, ConfigDict

from app.infrastructure.db.models import File
from app.modules.files.entity import ImageUrl


class WithImage(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    image_url: ImageUrl


class Owner:
    def __init__(self, image):
        self.image = image


def test_image_url_is_built_from_related_file():
    data = WithImage.model_validate(Owner(File(bucket="images", key="a.png")))

    assert data.image_url.endswith("/images/a.png")
    assert "image_url" in data.model_dump()


def test_no_image_gives_none():
    assert WithImage.model_validate(Owner(None)).image_url is None
