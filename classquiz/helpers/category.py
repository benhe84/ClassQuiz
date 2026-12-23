# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

import uuid

from classquiz.db import database

MAX_LENGTH = 40


def normalize(category: str | None) -> str:
    """Plain text on one line. The filter of MeiliSearch can't escape quotes and backslashes."""
    text = str(category or "").replace('"', "'").replace("\\", "/")
    return " ".join(text.split())[:MAX_LENGTH].strip()


async def get_categories(user_id: uuid.UUID | None = None) -> list[dict]:
    """
    Categories of all public quizzes, or of all quizzes of the given user.
    The names of categories that are only used in private quizzes never get to other users.
    """
    condition = "public" if user_id is None else "user_id = :user_id"
    rows = await database.fetch_all(
        f"""
        SELECT category AS name, count(*) AS count FROM quiz
        WHERE category IS NOT NULL AND {condition}
        GROUP BY category ORDER BY lower(category)
        """,  # nosec: the condition is one of the two texts above
        {} if user_id is None else {"user_id": user_id.hex},
    )
    return [{"name": row["name"], "count": row["count"]} for row in rows]


async def clean_category(category: str | None, user_id: uuid.UUID) -> str | None:
    """
    "physik" becomes "Physik" if that already exists,
    so that different spellings don't end up as different categories.
    """
    name = normalize(category)
    if not name:
        return None
    for existing in [*await get_categories(user_id), *await get_categories()]:
        if existing["name"].casefold() == name.casefold():
            return existing["name"]
    return name
