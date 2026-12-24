# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

import uuid
from typing import Literal

from pydantic import BaseModel, ValidationError

from classquiz.db.models import FileSource, Quiz, StorageItem


def clean_source(source: dict | None) -> dict | None:
    """Checks a source from a file. The links must not run scripts, so only websites are allowed."""
    try:
        data = FileSource.model_validate(source).model_dump()
    except ValidationError:
        return None
    if not all(data[key].startswith("https://") for key in ("title_url", "author_url", "license_url")):
        return None
    return data


class QuizSource(BaseModel):
    place: Literal["cover", "background", "question"]
    question: int | None = None
    source: FileSource


async def get_sources(quiz: Quiz) -> list[QuizSource]:
    """The known sources of all images of a quiz, in the order of the questions."""
    places = [("cover", None, quiz.cover_image), ("background", None, quiz.background_image)]
    places += [("question", i, question.get("image")) for i, question in enumerate(quiz.questions)]
    sources = []
    for place, question, image in places:
        try:
            item = await StorageItem.objects.get_or_none(id=uuid.UUID(image))
        except (ValueError, TypeError, AttributeError):
            continue
        if item is not None and item.source:
            sources.append(QuizSource(place=place, question=question, source=item.source))
    return sources
