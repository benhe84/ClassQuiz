# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0


import html
import io
import uuid
from datetime import datetime

import bleach
import magic
from aiohttp import ClientError, ClientSession
from fastapi import HTTPException
from pydantic import ValidationError

from classquiz.config import storage, ALLOWED_MIME_TYPES, ALLOWED_TAGS_FOR_QUIZ, arq
from classquiz.db.models import (
    ABCDQuizAnswer,
    Quiz,
    QuizQuestion,
    QuizQuestionType,
    StorageItem,
    TextQuizAnswer,
    User,
    VotingQuizAnswer,
)
from classquiz.kahoot_importer import Question
from classquiz.kahoot_importer.get import get as get_quiz


async def _download_image(url: str) -> bytes:
    async with ClientSession() as session, session.get(url) as resp:
        resp.raise_for_status()
        return await resp.read()


# Same colors as in frontend/src/lib/answer_style.ts
DEFAULT_COLORS = ["#5B50E0", "#FFB020", "#0F766E", "#FF7A8A"]

QUESTION_TYPES = {
    "quiz": QuizQuestionType.ABCD,
    "multiple_select_quiz": QuizQuestionType.CHECK,
    "survey": QuizQuestionType.VOTING,
    "multiple_select_poll": QuizQuestionType.VOTING,
    "jumble": QuizQuestionType.ORDER,
    "open_ended": QuizQuestionType.TEXT,
}


async def handle_image_upload(url: str, user: User) -> StorageItem | None:
    """Saves the image, or returns None if it isn't available. A missing image shouldn't stop the import."""
    try:
        image_bytes = await _download_image(url)
    except (ClientError, TimeoutError, ValueError) as e:
        print("Image could not be imported:", repr(e))
        return None
    mime_type = magic.from_buffer(image_bytes[:2048], mime=True)
    if mime_type not in ALLOWED_MIME_TYPES:
        return None
    file_obj = StorageItem(
        id=uuid.uuid4(),
        uploaded_at=datetime.now(),
        mime_type=mime_type,
        hash=None,
        user=user,
        size=0,
        deleted_at=None,
        alt_text=None,
        imported=True,
    )
    await file_obj.save()
    await storage.upload(file_name=file_obj.id.hex, file_data=io.BytesIO(image_bytes), mime_type=mime_type)
    await arq.enqueue_job("calculate_hash", file_obj.id.hex)
    return file_obj


def _clean(text: str | None, tags: list[str]) -> str:
    return bleach.clean(text or "", tags=tags, strip=True).strip()


def convert_question(q: Question) -> QuizQuestion | None:
    """Converts a question (without its image), or returns None if ClassQuiz has nothing similar."""
    question_type = QUESTION_TYPES.get(q.type)
    text = _clean(q.question, ALLOWED_TAGS_FOR_QUIZ)
    choices = q.choices or []
    if question_type is None or not text or not choices:
        return None
    # Answers without a text are images in Kahoot, which ClassQuiz can't show
    texts = [html.unescape(_clean(c.answer, [])) for c in choices]
    if not all(texts):
        return None
    colors = [DEFAULT_COLORS[i % len(DEFAULT_COLORS)] for i in range(len(choices))]
    if question_type == QuizQuestionType.TEXT:
        answers = [TextQuizAnswer(answer=text_, case_sensitive=False) for text_ in texts]
    elif len(choices) < 2:
        return None
    elif question_type in (QuizQuestionType.VOTING, QuizQuestionType.ORDER):
        answers = [VotingQuizAnswer(answer=text_, color=color) for text_, color in zip(texts, colors)]
    else:
        answers = [
            ABCDQuizAnswer(right=c.correct, answer=text_, color=color)
            for c, text_, color in zip(choices, texts, colors)
        ]
    return QuizQuestion(
        question=text,
        type=question_type,
        answers=answers,
        time=str(max(1, round((q.time or 20_000) / 1000))),
        image=None,
    )


async def import_quiz(quiz_id: uuid.UUID, user: User) -> tuple[Quiz, int]:
    """
    Imports a quiz from Kahoot.
    :param user: The user object
    :param quiz_id: The ID of the quiz to import.
    :return: The new quiz and the number of questions which couldn't be imported.
    """
    try:
        response = await get_quiz(str(quiz_id))
    except (ClientError, TimeoutError):
        raise HTTPException(status_code=502, detail="kahoot not reachable")
    except (ValidationError, ValueError):
        raise HTTPException(status_code=400, detail="unsupported")
    if isinstance(response, int):
        raise HTTPException(status_code=response if response in (403, 404) else 502, detail="kahoot")
    kahoot = response.kahoot

    converted = [(q, question) for q in kahoot.questions if (question := convert_question(q)) is not None]
    if not converted:
        raise HTTPException(status_code=400, detail="unsupported")

    uploaded_images: list[StorageItem] = []

    async def import_image(url: str | None) -> str | None:
        image = await handle_image_upload(url, user) if url else None
        if image is None:
            return None
        uploaded_images.append(image)
        return image.id.hex

    for q, question in converted:
        question.image = await import_image(q.image)

    # The quiz is private at first, so it must not be added to the public search
    quiz = Quiz(
        id=uuid.uuid4(),
        public=False,
        title=_clean(kahoot.title, ALLOWED_TAGS_FOR_QUIZ),
        description=_clean(kahoot.description, ALLOWED_TAGS_FOR_QUIZ) or "Importiert aus Kahoot!",
        created_at=datetime.now(),
        updated_at=datetime.now(),
        user_id=user.id,
        questions=[question.model_dump() for _, question in converted],
        imported_from_kahoot=True,
        cover_image=await import_image(kahoot.cover),
        kahoot_id=quiz_id,
    )
    await quiz.save()
    for img in uploaded_images:
        await quiz.storageitems.add(img)
    return quiz, len(kahoot.questions) - len(converted)
