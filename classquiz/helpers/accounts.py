# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

import os

from classquiz.cache import clear_cache_for_account
from classquiz.config import meilisearch, redis, settings, storage
from classquiz.db.models import ApiKey, Quiz, StorageItem, User, UserSession
from classquiz.storage.errors import DeletionFailedError

settings = settings()

# Long enough for a colleague to find the link after a weekend
PASSWORD_LINK_VALID_FOR = 7 * 24 * 60 * 60


async def get_admin_ids() -> set:
    """
    The accounts named in ADMINS manage all others. Without this setting, it is the oldest account,
    which usually belongs to the person who has set up the server.
    """
    if settings.admins:
        return {user.id for user in await User.objects.filter(username__in=settings.admins).all()}
    oldest = await User.objects.order_by(User.created_at.asc()).limit(1).all()
    return {user.id for user in oldest}


async def sign_out_everywhere(user: User) -> None:
    await UserSession.objects.filter(user=user.id).delete()
    # The owner of an API key is cached for an hour
    for key in await ApiKey.objects.filter(user=user.id).all():
        await redis.delete(f"apikey:{key.key}")
    await clear_cache_for_account(user)


async def create_password_link(user: User) -> str:
    """The link contains the only copy of the token. Whoever has it can set a new password."""
    token = os.urandom(32).hex()
    await redis.set(f"reset_passwd:{token}", str(user.id), ex=PASSWORD_LINK_VALID_FOR)
    return f"{settings.root_address}/account/password-reset?token={token}"


async def _delete_files(user: User) -> None:
    items = await StorageItem.objects.select_related(StorageItem.quizzes).filter(user=user.id, deleted_at=None).all()
    # Somebody else may use a file of this account in a shared quiz, it has to stay there
    unused = [item for item in items if all(quiz.user_id.id == user.id for quiz in item.quizzes)]
    for item in unused:
        try:
            await storage.delete([item.storage_path or item.id.hex])
        except DeletionFailedError:
            print("Deletion Error", item.id)
        await item.delete()


async def delete_account(user: User) -> None:
    """Deletes the account with everything that belongs to it."""
    await sign_out_everywhere(user)
    public_quizzes = [str(quiz.id) for quiz in await Quiz.objects.filter(user_id=user.id, public=True).all()]
    if public_quizzes:
        meilisearch.index(settings.meilisearch_index).delete_documents(public_quizzes)
    await _delete_files(user)
    await Quiz.objects.filter(user_id=user.id).delete()
    await User.objects.filter(id=user.id).delete()
    await clear_cache_for_account(user)
    await redis.delete("global_user_count", "global_quiz_count")
