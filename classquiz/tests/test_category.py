# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

import time
import uuid

import pytest

from classquiz.tests import example_quiz
from classquiz.tests.test_api_keys import as_user
from classquiz.tests.test_regressions import server  # noqa: F401

URL = "/api/v1/quiz"


def save(client, user, category=None, public=False, quiz_id=None) -> str:
    query = f"edit=true&quiz_id={quiz_id}" if quiz_id else "edit=false"
    token = client.post(f"/api/v1/editor/start?{query}", headers=user).json()["token"]
    quiz = {**example_quiz, "public": public, "category": category}
    res = client.post(f"/api/v1/editor/finish?edit_id={token}", json=quiz, headers=user)
    assert res.status_code == 200, res.text
    return quiz_id or client.get(f"{URL}/overview", headers=user).json()[0]["id"]


def get(client, user, quiz_id) -> str | None:
    quizzes = client.get(f"{URL}/overview", headers=user).json()
    return next(quiz["category"] for quiz in quizzes if quiz["id"] == quiz_id)


def names(client, kind, user=None) -> list[str]:
    return [c["name"] for c in client.get(f"{URL}/categories", headers=user).json()[kind]]


def search(client, category, tries=30) -> list[str]:
    for _ in range(tries):  # MeiliSearch needs a moment
        hits = client.post("/api/v1/search/", json={"q": "*", "category": category}).json()["hits"]
        if hits:
            break
        time.sleep(0.1)
    return [hit["id"] for hit in hits]


@pytest.mark.parametrize("value, expected", [("  Lern  feld 4 ", "Lern feld 4"), ("", None), (None, None)])
def test_save_and_edit(server, value, expected):  # noqa: F811
    user = as_user(server)
    quiz_id = save(server, user, value)
    assert get(server, user, quiz_id) == expected
    save(server, user, "Andere", quiz_id=quiz_id)
    assert get(server, user, quiz_id) == "Andere"
    save(server, user, None, quiz_id=quiz_id)
    assert get(server, user, quiz_id) is None


def test_private_names_stay_private(server):  # noqa: F811
    owner, other = as_user(server), as_user(server)
    name = f"Geheim {uuid.uuid4().hex[:8]}"
    save(server, owner, name)
    assert names(server, "own", owner) == [name]
    assert name not in names(server, "public") + names(server, "own", other)


def test_same_name_in_other_spelling(server):  # noqa: F811
    user = as_user(server)
    name = f"Fach {uuid.uuid4().hex[:8]}"
    save(server, user, name)
    save(server, user, name.upper())
    assert server.get(f"{URL}/categories", headers=user).json()["own"] == [{"name": name, "count": 2}]


def test_change_only_the_category(server):  # noqa: F811
    owner, other = as_user(server), as_user(server)
    quiz_id = save(server, owner)
    url = f"{URL}/category/{quiz_id}"
    assert server.patch(url, json={"category": "Fremd"}, headers=other).status_code == 404
    assert server.patch(url, json={"category": "X" * 60}, headers=owner).json() == {"category": "X" * 40}
    assert get(server, owner, quiz_id) == "X" * 40


def test_filter_of_the_public_search(server):  # noqa: F811
    user = as_user(server)
    # Quotes must not break out of the filter
    name = f'A "b" \\ {uuid.uuid4().hex[:8]}'
    quiz_id = save(server, user, name, public=True)
    save(server, user, "Anderes Fach", public=True)
    assert search(server, name) == [quiz_id]
    assert name.replace('"', "'").replace("\\", "/") in names(server, "public")
    assert search(server, f"{name}x", tries=1) == []


def test_export_and_import(server):  # noqa: F811
    user = as_user(server)
    quiz_id = save(server, user, "Physik")
    data = server.get(f"/api/v1/eximport/{quiz_id}", headers=user).content
    res = server.post("/api/v1/eximport/", files={"file": ("quiz.cqa", data)}, headers=user)
    assert res.status_code == 200
    assert get(server, user, res.json()["id"]) == "Physik"
