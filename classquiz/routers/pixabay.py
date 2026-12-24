# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0


from datetime import datetime
from io import BytesIO
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Query

from classquiz.auth import get_current_user
from classquiz.config import ALLOWED_MIME_TYPES, arq, redis, settings, storage
from classquiz.db.models import PublicStorageItem, StorageItem, User
from classquiz.helpers.pixabay import (
    BoolInput,
    GetImagesParams,
    GetImagesResponse,
    PixabayError,
    download_image,
    get_images,
)

settings = settings()
router = APIRouter()

LANGUAGES = ("cs da de en es fr id it hu nl no pl pt ro sk fi sv tr vi th bg ru el ja ko zh").split()


def _get_key() -> str:
    if not settings.pixabay_api_key:
        raise HTTPException(status_code=423, detail="Pixabay not set up")
    return settings.pixabay_api_key


def _to_http_error(error: PixabayError) -> HTTPException:
    print(f"Pixabay: {error.status} {error.message}")
    if error.status == 429:
        return HTTPException(status_code=429, detail="Too many requests to Pixabay")
    if error.status in (401, 403) or "key" in error.message.lower():
        return HTTPException(status_code=424, detail="Pixabay rejects the API key")
    return HTTPException(status_code=502, detail="Pixabay not reachable")


@router.get("/images")
async def search_pixabay_images(
    query: str = Query("", max_length=100),
    page: int = Query(1, ge=1, le=25),
    lang: str = "en",
    user: User = Depends(get_current_user),
) -> GetImagesResponse:
    key = _get_key()
    query = " ".join(query.split())
    lang = lang[:2].lower() if lang[:2].lower() in LANGUAGES else "en"
    # Pixabay asks to keep results for 24 hours
    cache_key = f"pixabay:{lang}:{page}:{query.lower()}"
    if cached := await redis.get(cache_key):
        return GetImagesResponse.model_validate_json(cached)
    try:
        found = await get_images(key, GetImagesParams(q=query, lang=lang, safesearch=BoolInput.true, page=page))
    except PixabayError as e:
        raise _to_http_error(e) from e
    # The addresses of the images are valid for 24 hours, so stay below that
    await redis.set(cache_key, found.model_dump_json(), ex=23 * 3600)
    return found


@router.post("/save")
async def save_pixabay_image(id: int, user: User = Depends(get_current_user)) -> PublicStorageItem:
    key = _get_key()
    if user.storage_used > settings.free_storage_limit:
        raise HTTPException(status_code=409, detail="Storage limit reached")
    try:
        images = await get_images(key, GetImagesParams(id=str(id), safesearch=BoolInput.true))
        if not images.hits:
            raise HTTPException(status_code=404, detail="Pixabay file not found")
        image = images.hits[0]
        file_data, content_type = await download_image(image.largeImageURL)
    except PixabayError as e:
        raise _to_http_error(e) from e
    if content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=502, detail="Pixabay didn't send an image")
    file_id = uuid4()
    await storage.upload(file_name=file_id.hex, file_data=BytesIO(file_data), mime_type=content_type)
    file_obj: StorageItem = StorageItem(
        id=file_id,
        uploaded_at=datetime.now(),
        mime_type=content_type,
        hash=None,
        user=user,
        size=0,
        deleted_at=None,
        alt_text=None,
        imported=True,
        source=image.get_source().model_dump(),
    )
    await file_obj.save()
    await arq.enqueue_job("calculate_hash", file_id.hex)
    return PublicStorageItem.from_db_model(file_obj)
