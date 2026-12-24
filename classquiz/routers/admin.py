# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0


import os
import uuid
from datetime import datetime

import bleach
from email_validator import EmailNotValidError, validate_email
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from classquiz.auth import get_admin_user, get_current_user, get_password_hash
from classquiz.config import redis
from classquiz.db import database
from classquiz.db.models import User
from classquiz.helpers.accounts import create_password_link, delete_account, get_admin_ids, sign_out_everywhere
from classquiz.helpers.avatar import gzipped_user_avatar

router = APIRouter()


class Account(BaseModel):
    id: uuid.UUID
    username: str
    email: str
    created_at: datetime
    last_seen: datetime | None
    quizzes: int
    verified: bool
    locked: bool
    is_admin: bool


class NewAccount(BaseModel):
    username: str
    email: str


class PasswordLink(BaseModel):
    link: str


class LockInput(BaseModel):
    locked: bool


@router.get("/status")
async def get_status(user: User = Depends(get_current_user)) -> dict[str, bool]:
    """Tells the frontend whether it should show the page for the accounts."""
    return {"admin": user.id in await get_admin_ids()}


@router.get("/users")
async def list_accounts(_: User = Depends(get_admin_user)) -> list[Account]:
    admins = await get_admin_ids()
    rows = await database.fetch_all("""
        SELECT u.id, u.username, u.email, u.created_at, u.verified, u.locked,
            (SELECT max(s.last_seen) FROM user_sessions s WHERE s."user" = u.id) AS last_seen,
            (SELECT count(*) FROM quiz q WHERE q.user_id = u.id) AS quizzes
        FROM users u ORDER BY lower(u.username)
        """)
    return [
        Account(**{**dict(row), "id": (user_id := uuid.UUID(row["id"]))}, is_admin=user_id in admins) for row in rows
    ]


@router.post("/users")
async def create_account(data: NewAccount, _: User = Depends(get_admin_user)) -> PasswordLink:
    """Works even if the registration is disabled. The person chooses the password with the returned link."""
    username = bleach.clean(data.username, tags=[], strip=True).strip()
    # A name with 32 characters could be mixed up with an id
    if not 3 <= len(username) <= 20:
        raise HTTPException(status_code=422, detail="username invalid")
    try:
        validate_email(data.email.strip(), check_deliverability=False)
    except EmailNotValidError:
        raise HTTPException(status_code=422, detail="email invalid")
    email = data.email.strip()
    if await User.objects.filter((User.email == email) | (User.username == username)).exists():
        raise HTTPException(status_code=409, detail="User already exists")
    user = User(
        id=uuid.uuid4(),
        username=username,
        email=email,
        # Nobody knows this password, but the login page behaves like for any other account
        password=get_password_hash(os.urandom(32).hex()),
        verified=True,
        avatar=gzipped_user_avatar(),
        created_at=datetime.now(),
    )
    await user.save()
    await redis.delete("global_user_count")
    return PasswordLink(link=await create_password_link(user))


async def _get_managed_account(**criteria) -> User:
    """Accounts of the administration can't be changed here, so nobody can lock themselves out."""
    user = await User.objects.get_or_none(**criteria)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.id in await get_admin_ids():
        raise HTTPException(status_code=409, detail="This account manages all others")
    return user


@router.post("/users/{user_id}/password-link")
async def new_password_link(user_id: uuid.UUID, _: User = Depends(get_admin_user)) -> PasswordLink:
    user = await _get_managed_account(id=user_id)
    if not user.verified:
        # The person gets the link from the administration, a confirmation by email isn't needed anymore
        await user.update(verified=True, verify_key=None)
    return PasswordLink(link=await create_password_link(user))


@router.patch("/users/{user_id}")
async def lock_account(user_id: uuid.UUID, data: LockInput, _: User = Depends(get_admin_user)) -> None:
    """A locked account keeps its quizzes, but nobody can use it. All devices are signed out at once."""
    user = await _get_managed_account(id=user_id)
    await user.update(locked=data.locked)
    await sign_out_everywhere(user)


@router.delete("/user/id")
async def delete_user_by_id(user_id: uuid.UUID, _: User = Depends(get_admin_user)):
    await delete_account(await _get_managed_account(id=user_id))
    return {"deleted": 1}


@router.delete("/user/username")
async def delete_user_by_username(username: str, _: User = Depends(get_admin_user)):
    await delete_account(await _get_managed_account(username=username))
    return {"deleted": 1}


@router.delete("/user/email")
async def delete_user_by_email(email: str, _: User = Depends(get_admin_user)):
    await delete_account(await _get_managed_account(email=email))
    return {"deleted": 1}
