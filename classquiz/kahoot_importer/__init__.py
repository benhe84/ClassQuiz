# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0


from typing import Any
from uuid import UUID

from pydantic import BaseModel


class _CoverMetadata(BaseModel):
    id: UUID | None = None
    resources: str | None = None


class _CreatorAvatar(BaseModel):
    url: str | None = None
    id: UUID | None = None
    type: str | None = None
    bitmojiAvatarId: str | None = None
    altText: str | None = None
    contentType: str | None = None
    width: int | None = None
    height: int | None = None


class _LastEdit(BaseModel):
    editorUserId: UUID
    editorUsername: str
    editTimestamp: int


class _ImageMetadata(BaseModel):
    id: UUID | None = None
    content_type: str | None = None
    width: int | None = None
    height: int | None = None
    resources: str | None = None


class _SampleQuestion(BaseModel):
    image: str | None = None
    imageMetadata: _ImageMetadata | None = None
    title: str
    type: str
    time: int | None = None


class _Access(BaseModel):
    groupRead: list[Any | None]
    folderGroupIds: list[Any | None]


class Card(BaseModel):
    type: str
    title: str
    description: str
    slug: str
    cover: str | None = None
    coverMetadata: _CoverMetadata | dict[None, None] | None = None
    draftExists: bool
    inventoryItemIds: list[Any] | None = None
    number_of_questions: int
    creator: UUID
    creator_username: str
    creator_avatar: _CreatorAvatar | dict[None, None] | None = None
    badges: list[str]
    visibility: int
    locked: bool
    writeProtection: bool
    lastEdit: _LastEdit | None = None
    featured: bool
    young_featured: bool
    sponsored: bool
    draft: bool
    combined: bool
    compatibility_level: int
    sample_questions: list[_SampleQuestion]
    number_of_plays: int
    number_of_players: int
    total_favourites: int
    question_types: list[str]
    created: int
    modified: int
    access: _Access
    duplication_disabled: bool
    uuid: UUID


class _Entity(BaseModel):
    card: Card


class Choice(BaseModel):
    # Answers can also consist of just an image
    answer: str | None = None
    correct: bool = False


class Question(BaseModel):
    # Slides, for example, have neither a question nor answers
    type: str = "quiz"
    question: str | None = None
    time: int | None = None
    choices: list[Choice] | None = None
    image: str | None = None


class Kahoot(BaseModel):
    """Only the fields which are needed for the import. Kahoot adds and removes the others from time to time."""

    title: str
    description: str | None = None
    cover: str | None = None
    questions: list[Question]
