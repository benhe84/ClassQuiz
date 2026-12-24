# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from classquiz.auth import get_current_user
from classquiz.db.models import QuizShare, User
from classquiz.helpers.access import Access, get_quiz

router = APIRouter()


class Share(BaseModel):
    user_id: uuid.UUID
    username: str
    can_edit: bool


class ShareInput(BaseModel):
    user: str  # username or email
    can_edit: bool = False


async def _list(quiz_id: uuid.UUID) -> list[Share]:
    shares = await QuizShare.objects.select_related("user").filter(quiz=quiz_id).all()
    return sorted(
        (Share(user_id=s.user.id, username=s.user.username, can_edit=s.can_edit) for s in shares),
        key=lambda share: share.username.lower(),
    )


async def _check_owner(quiz_id: uuid.UUID, user: User) -> None:
    if await get_quiz(quiz_id, user, Access.OWNER) is None:
        raise HTTPException(status_code=404, detail="quiz not found")


@router.get("/{quiz_id}")
async def list_shares(quiz_id: uuid.UUID, user: User = Depends(get_current_user)) -> list[Share]:
    await _check_owner(quiz_id, user)
    return await _list(quiz_id)


@router.put("/{quiz_id}")
async def share_quiz(quiz_id: uuid.UUID, data: ShareInput, user: User = Depends(get_current_user)) -> list[Share]:
    """Shares the quiz with somebody or changes what this person may do."""
    await _check_owner(quiz_id, user)
    name = data.user.strip()
    other = await User.objects.get_or_none(**{"email" if "@" in name else "username": name})
    if other is None:
        raise HTTPException(status_code=422, detail="user not found")
    if other.id == user.id:
        raise HTTPException(status_code=400, detail="It is your own quiz")
    share = await QuizShare.objects.get_or_none(quiz=quiz_id, user=other.id)
    if share is None:
        await QuizShare(id=uuid.uuid4(), quiz=quiz_id, user=other.id, can_edit=data.can_edit).save()
    else:
        await share.update(can_edit=data.can_edit)
    return await _list(quiz_id)


@router.delete("/{quiz_id}/{user_id}")
async def stop_sharing(quiz_id: uuid.UUID, user_id: uuid.UUID, user: User = Depends(get_current_user)) -> None:
    """The owner can remove everyone, all others only themselves."""
    if user_id != user.id:
        await _check_owner(quiz_id, user)
    share = await QuizShare.objects.get_or_none(quiz=quiz_id, user=user_id)
    if share is None:
        raise HTTPException(status_code=404, detail="share not found")
    await share.delete()
