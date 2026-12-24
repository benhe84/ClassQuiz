# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

import uuid
from datetime import datetime
from tempfile import SpooledTemporaryFile

import bleach
from fastapi import HTTPException

from classquiz.config import ALLOWED_TAGS_FOR_QUIZ, arq, redis, settings, storage
from classquiz.db.models import Quiz, StorageItem, User
from classquiz.helpers import extract_image_ids_from_quiz
from classquiz.helpers.category import clean_category

settings = settings()


async def _copy_file(image: str, user: User) -> str | None:
    """
    Files belong to one account, which can delete them at any time. Therefore, somebody else gets an own copy.
    Returns the id of the file to use, or None if the file is gone.
    """
    try:
        item = await StorageItem.objects.get_or_none(id=uuid.UUID(image), deleted_at=None)
    except ValueError:
        return image  # files of very old versions have no entry in the database
    if item is None:
        return None
    if item.user is not None and item.user.id == user.id:
        return image
    chunks = storage.download(item.storage_path or item.id.hex)
    if chunks is None:
        return None
    file_id = uuid.uuid4()
    with SpooledTemporaryFile(max_size=5_000_000) as file:
        async for chunk in chunks:
            file.write(chunk)
        file.seek(0)
        await storage.upload(file_name=file_id.hex, file_data=file, mime_type=item.mime_type)
    await StorageItem(
        id=file_id,
        uploaded_at=datetime.now(),
        mime_type=item.mime_type,
        user=user,
        size=0,
        alt_text=item.alt_text,
        filename=item.filename,
        imported=item.imported,
        source=item.source,
    ).save()
    await arq.enqueue_job("calculate_hash", file_id.hex)
    return file_id.hex


async def create_copy(
    user: User,
    title: str,
    description: str | None,
    questions: list[dict],
    cover_image: str | None = None,
    background_image: str | None = None,
    background_color: str | None = None,
    category: str | None = None,
) -> Quiz:
    """Creates a private quiz of the user from the questions of another quiz or a result."""
    title = bleach.clean(title, tags=ALLOWED_TAGS_FOR_QUIZ, strip=True).strip()
    if not 3 <= len(title) <= 500:
        raise HTTPException(status_code=400, detail="Title doesn't have the correct length")
    db_user = await User.objects.get(id=user.id)
    if db_user.storage_used > settings.free_storage_limit:
        raise HTTPException(status_code=409, detail="Storage limit reached")

    copied: dict[str, str | None] = {}

    async def copy(image: str | None) -> str | None:
        if not image:
            return None
        if image not in copied:
            copied[image] = await _copy_file(image, db_user)
        return copied[image]

    quiz = Quiz(
        id=uuid.uuid4(),
        public=False,
        title=title,
        description=description or "",
        created_at=datetime.now(),
        updated_at=datetime.now(),
        user_id=user.id,
        questions=[{**question, "image": await copy(question.get("image"))} for question in questions],
        cover_image=await copy(cover_image),
        background_image=await copy(background_image),
        background_color=background_color,
        category=await clean_category(category, user.id),
    )
    await quiz.save()
    await redis.delete("global_quiz_count")
    for image in set(extract_image_ids_from_quiz(quiz)):
        if "--" in image:
            continue
        item = await StorageItem.objects.get_or_none(id=uuid.UUID(image))
        if item is not None:
            await quiz.storageitems.add(item)
    return quiz
