# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0


import asyncio
import enum
from urllib.parse import quote

from aiohttp import ClientError, ClientSession, ClientTimeout
from pydantic import BaseModel

from classquiz.db.models import FileSource


class ImageType(str, enum.Enum):
    all = "all"
    photo = "photo"
    illustration = "illustration"
    vector = "vector"


class Orientation(str, enum.Enum):
    all = "all"
    horizontal = "horizontal"
    vertical = "vertical"


class Category(str, enum.Enum):
    backgrounds = "backgrounds"
    fashion = "fashion"
    nature = "nature"
    science = "science"
    education = "education"
    feelings = "feelings"
    health = "health"
    people = "people"
    religion = "religion"
    places = "places"
    animals = "animals"
    industry = "industry"
    computer = "computer"
    food = "food"
    sports = "sports"
    transportation = "transportation"
    travel = "travel"
    buildings = "buildings"
    business = "business"
    music = "music"


class Colors(str, enum.Enum):
    grayscale = "grayscale"
    transparent = "transparent"
    red = "red"
    orange = "orange"
    yellow = "yellow"
    green = "green"
    turquoise = "turquoise"
    blue = "blue"
    lilac = "lilac"
    pink = "pink"
    white = "white"
    gray = "gray"
    black = "black"
    brown = "brown"


class Order(str, enum.Enum):
    popular = "popular"
    latest = "latest"


class BoolInput(str, enum.Enum):
    true = "true"
    false = "false"


class GetImagesParams(BaseModel):
    q: str = ""
    lang: str = "en"
    id: str = ""
    image_type: ImageType = ImageType.all
    orientation: Orientation = Orientation.all
    category: Category | str = ""
    min_width: int = 0
    min_height: int = 0
    colors: Colors | str = ""
    editors_choice: BoolInput = BoolInput.false
    safesearch: BoolInput = BoolInput.false
    order: Order = Order.popular
    page: int = 1
    pretty: BoolInput = BoolInput.false


class Hit(BaseModel):
    """Only the fields that are used, so new or removed fields at Pixabay don't break the search."""

    id: int
    pageURL: str
    type: str = "photo"
    tags: str = ""
    webformatURL: str
    largeImageURL: str
    user: str = ""
    user_id: int | None = None

    def get_source(self) -> FileSource:
        """Pixabay images have no title, so the tags are used instead."""
        media = "photo" if self.type == "photo" else "illustration" if self.type == "illustration" else "graphic"
        profile = f"{quote(self.user)}-{self.user_id}/" if self.user_id else ""
        return FileSource(
            media=media,
            title=self.tags or f"Pixabay {self.id}",
            title_url=self.pageURL,
            author=self.user or "Pixabay",
            author_url=f"https://pixabay.com/users/{profile}",
            license="Pixabay",
            license_url="https://pixabay.com/service/license-summary/",
        )


class GetImagesResponse(BaseModel):
    total: int
    totalHits: int
    hits: list[Hit]


class PixabayError(Exception):
    """Pixabay didn't answer the request, status is None if it couldn't be reached."""

    def __init__(self, status: int | None = None, message: str = ""):
        super().__init__(message)
        self.status = status
        self.message = message


async def get_images(api_key: str, params: GetImagesParams) -> GetImagesResponse:
    query = {k: v for k, v in params.model_dump(mode="json").items() if v != ""}
    try:
        async with (
            ClientSession(timeout=ClientTimeout(total=15)) as session,
            session.get("https://pixabay.com/api/", params={"key": api_key, **query}) as resp,
        ):
            if resp.status != 200:
                raise PixabayError(resp.status, (await resp.text())[:200])
            return GetImagesResponse.model_validate(await resp.json())
    except (ClientError, asyncio.TimeoutError, ValueError) as e:
        raise PixabayError(message=type(e).__name__) from e


async def download_image(url: str) -> tuple[bytes, str]:
    try:
        async with ClientSession(timeout=ClientTimeout(total=30)) as session, session.get(url) as resp:
            if resp.status != 200:
                raise PixabayError(resp.status)
            return await resp.read(), resp.headers.get("Content-Type", "").split(";")[0]
    except (ClientError, asyncio.TimeoutError) as e:
        raise PixabayError(message=type(e).__name__) from e
