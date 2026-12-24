# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

import random
from datetime import datetime, timedelta

from classquiz.config import settings
from classquiz.db.models import GameResults

settings = settings()


def get_anonymize_date(result: GameResults) -> datetime | None:
    """When the nicknames of this result are removed, None if that already happened or is switched off."""
    if result.anonymized or settings.anonymize_results_after_days <= 0:
        return None
    return result.timestamp + timedelta(days=settings.anonymize_results_after_days)


async def anonymize_result(result: GameResults) -> None:
    """
    Replaces the nicknames by "Person 1", "Person 2" and so on. The answers of one person stay together,
    so the evaluation still works. The extra field is removed, because it could contain a name, too.
    """
    names = {answer["username"] for question in result.answers for answer in question}
    names |= set(result.player_scores or {}) | set(result.teams or {})
    # In random order, otherwise the number could tell something about the person
    order = random.sample(sorted(names), len(names))
    new_names = {name: f"Person {i + 1}" for i, name in enumerate(order)}

    def rename(data: dict | None) -> dict | None:
        return None if data is None else {new_names[name]: value for name, value in data.items()}

    await result.update(
        _columns=["answers", "player_scores", "teams", "custom_field_data", "anonymized"],
        answers=[[{**a, "username": new_names[a["username"]]} for a in question] for question in result.answers],
        player_scores=rename(result.player_scores),
        teams=rename(result.teams),
        custom_field_data={},
        anonymized=True,
    )


async def anonymize_old_results() -> int:
    days = settings.anonymize_results_after_days
    if days <= 0:
        return 0
    count = 0
    limit = datetime.now() - timedelta(days=days)
    while results := (
        await GameResults.objects.filter(GameResults.timestamp < limit).filter(anonymized=False).limit(50).all()
    ):
        for result in results:
            await anonymize_result(result)
            count += 1
    return count
