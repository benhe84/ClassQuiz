# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0


import asyncio
import uuid
from typing import Optional

import asyncpg.exceptions
import bleach
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel

from classquiz.config import (
    settings,
    redis,
    storage,
    meilisearch,
    ALLOWED_TAGS_FOR_QUIZ,
    arq,
)
from classquiz.db.models import Quiz, QuizInput, User, QuizQuestionType, StorageItem
from classquiz.auth import get_current_user
import os
from datetime import datetime
from uuid import UUID

from classquiz.helpers.access import Access, get_access, get_quiz
from classquiz.helpers.category import clean_category
from classquiz.helpers import (
    get_meili_data,
    check_image_string,
    extract_image_ids_from_quiz,
)
from classquiz.storage.errors import DeletionFailedError

settings = settings()

router = APIRouter()

allowed_image_extensions = [".gif", ".jpg", ".jpeg", ".png", ".svg", ".webp", ".jfif"]


class InitEditorResponse(BaseModel):
    token: str


class EditSessionData(BaseModel):
    quiz_id: UUID
    edit: bool
    user_id: UUID


async def delete_images_for_edit_id(edit_id: str):
    await asyncio.sleep(30)
    res = await redis.lrange(f"edit_session:{edit_id}:images", 0, -1)
    if len(res) != 0:
        for image_id in res:
            await storage.delete([image_id])


@router.post("/start", response_model=InitEditorResponse)
async def init_editor(edit: bool, quiz_id: Optional[UUID] = None, user: User = Depends(get_current_user)):
    if edit and quiz_id is not None and await get_quiz(quiz_id, user, Access.EDIT) is None:
        raise HTTPException(status_code=404, detail="Quiz not found")
    if not edit and quiz_id is not None:
        raise HTTPException(status_code=400, detail="You can't choose the id for your quiz")
    if edit and quiz_id is None:
        raise HTTPException(status_code=400, detail="Edit can't be true if quiz_id is None")
    if quiz_id is None:
        quiz_id = uuid.uuid4()
    edit_id = os.urandom(4).hex()
    await redis.sadd("edit_sessions", edit_id)
    await redis.set(
        f"edit_session:{edit_id}",
        EditSessionData(quiz_id=quiz_id, edit=edit, user_id=user.id).model_dump_json(),
        ex=3600,
    )
    return InitEditorResponse(token=edit_id)


@router.post("/finish")
async def finish_edit(edit_id: str, quiz_input: QuizInput, last_change: datetime | None = None):
    """
    If last_change is the time of the last change that the editor knows, the request fails with 409
    when somebody else has saved the quiz in the meantime.
    """
    session_data = await redis.get(f"edit_session:{edit_id}")
    if session_data is None:
        raise HTTPException(status_code=401, detail="Edit ID not found!")
    session_data = EditSessionData.model_validate_json(session_data)
    old_quiz_data: Quiz | None = await Quiz.objects.get_or_none(id=session_data.quiz_id)
    access = Access.OWNER
    if session_data.edit:
        # The permission may have been withdrawn since the editor was opened
        access = Access.NONE if old_quiz_data is None else await get_access(old_quiz_data, session_data.user_id)
        if access < Access.EDIT:
            raise HTTPException(status_code=404, detail="Quiz not found")
        if last_change is not None and old_quiz_data.updated_at != last_change.replace(tzinfo=None):
            raise HTTPException(status_code=409, detail="The quiz was changed in the meantime")
        if access != Access.OWNER:
            # Only the owner decides who can see the quiz
            quiz_input.public = old_quiz_data.public
    quiz_input.title = bleach.clean(quiz_input.title, tags=ALLOWED_TAGS_FOR_QUIZ, strip=True)
    quiz_input.description = bleach.clean(quiz_input.description, tags=ALLOWED_TAGS_FOR_QUIZ, strip=True)
    if quiz_input.background_color is not None:
        quiz_input.background_color = bleach.clean(quiz_input.background_color, tags=[], strip=True)

    for i, question in enumerate(quiz_input.questions):
        if question.type == QuizQuestionType.ABCD or question.type == QuizQuestionType.VOTING:
            for i2, answer in enumerate(question.answers):
                if answer.color is not None:
                    quiz_input.questions[i].answers[i2].color = bleach.clean(answer.color, tags=[], strip=True)
                if answer.answer == "":
                    quiz_input.questions[i].answers[i2].answer = None
        if question.type == QuizQuestionType.GAP:
            question.answers.wrong_words = [word.strip() for word in question.answers.wrong_words if word.strip()]
        if question.code is not None:
            # Trailing spaces and tabs would only make the lines wider
            lines = question.code.replace("\r\n", "\n").expandtabs(4).split("\n")
            question.code = "\n".join(line.rstrip() for line in lines).strip("\n") or None

    quiz_input.category = await clean_category(quiz_input.category, session_data.user_id)

    images_to_delete = []

    for i, question in enumerate(quiz_input.questions):
        image = question.image
        quiz_input.questions[i].question = bleach.clean(
            quiz_input.questions[i].question, tags=ALLOWED_TAGS_FOR_QUIZ, strip=True
        )
        if image == "":
            question.image = None
        if image is not None and not check_image_string(image)[0]:
            raise HTTPException(status_code=400, detail="Image URL(s) aren't valid!")

    if quiz_input.cover_image == "":
        quiz_input.cover_image = None

    if quiz_input.cover_image is not None and not check_image_string(quiz_input.cover_image)[0]:
        raise HTTPException(status_code=400, detail="image url is not valid")

    if quiz_input.background_image is not None and not check_image_string(quiz_input.background_image)[0]:
        raise HTTPException(status_code=400, detail="image url is not valid")

    if session_data.edit:
        await arq.enqueue_job("quiz_update", old_quiz_data, old_quiz_data.id, _defer_by=2)
        quiz = old_quiz_data
        quiz.title = quiz_input.title
        quiz.public = quiz_input.public
        quiz.description = quiz_input.description
        quiz.updated_at = datetime.now()
        quiz.questions = quiz_input.model_dump()["questions"]
        quiz.cover_image = quiz_input.cover_image
        quiz.background_color = quiz_input.background_color
        quiz.background_image = quiz_input.background_image
        quiz.category = quiz_input.category
        quiz.mod_rating = None
        for image in images_to_delete:
            if image is not None:
                try:
                    await storage.delete([image])
                except DeletionFailedError:
                    pass
        await redis.srem("edit_sessions", edit_id)
        await redis.delete(f"edit_session:{edit_id}")
        await redis.delete(f"edit_session:{edit_id}:images")
        await quiz.update()
        # The index has to be updated after the changes, otherwise the search keeps showing the old title
        if quiz.public:
            meilisearch.index(settings.meilisearch_index).add_documents([await get_meili_data(quiz)])
        else:
            meilisearch.index(settings.meilisearch_index).delete_document(str(quiz.id))
        return quiz
    else:
        quiz = Quiz(
            **quiz_input.model_dump(),
            user_id=session_data.user_id,
            id=session_data.quiz_id,
            created_at=datetime.now(),
            updated_at=datetime.now(),
        )

        await redis.delete("global_quiz_count")
        if quiz_input.public:
            meilisearch.index(settings.meilisearch_index).add_documents([await get_meili_data(quiz)])
        try:
            await redis.srem("edit_sessions", edit_id)
            await redis.delete(f"edit_session:{edit_id}")
            await redis.delete(f"edit_session:{edit_id}:images")
            await quiz.save()
        except asyncpg.exceptions.UniqueViolationError:
            raise HTTPException(status_code=400, detail="The quiz already exists")
        new_images = extract_image_ids_from_quiz(quiz)
        for image in new_images:
            item = await StorageItem.objects.get_or_none(id=uuid.UUID(image))
            if item is None:
                continue
            await quiz.storageitems.add(item)
