# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

import enum
import uuid

from classquiz.db.models import Quiz, QuizShare, User


class Access(enum.IntEnum):
    """What somebody may do with a quiz. Every level includes the ones before."""

    NONE = 0
    PUBLIC = 1
    USE = 2  # shared: view, play, copy, print
    EDIT = 3  # shared: additionally edit
    OWNER = 4


async def get_access(quiz: Quiz, user_id: uuid.UUID | None) -> Access:
    if user_id is not None:
        if quiz.user_id.id == user_id:
            return Access.OWNER
        share = await QuizShare.objects.get_or_none(quiz=quiz.id, user=user_id)
        if share is not None:
            return Access.EDIT if share.can_edit else Access.USE
    return Access.PUBLIC if quiz.public else Access.NONE


async def get_quiz(quiz_id: uuid.UUID, user: User | None, needed: Access = Access.PUBLIC, **kwargs) -> Quiz | None:
    """Returns the quiz if the user has at least the needed access. Otherwise, it looks like it doesn't exist."""
    quiz = await Quiz.objects.get_or_none(id=quiz_id, **kwargs)
    if quiz is None or await get_access(quiz, user.id if user else None) < needed:
        return None
    return quiz
