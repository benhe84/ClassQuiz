# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

from classquiz.tests.test_regressions import register, server  # noqa: F401
from classquiz.tests import example_quiz

URL = "/api/v1/users/api_keys"


def as_user(client) -> dict:
    _, cookies = register(client)
    client.cookies.clear()
    # The cookies are only sent over https, so they are set as a header
    return {"Cookie": "; ".join(f"{name}={value}" for name, value in cookies.items())}


def test_api_keys_are_listed_and_deleted(server):  # noqa: F811
    owner, other = as_user(server), as_user(server)
    key = server.post(URL, headers=owner).json()["key"]
    assert server.get(URL, headers=owner).json() == [{"key": key}]
    assert server.get(URL, headers=other).json() == []
    assert server.delete(URL, params={"api_key": key}, headers=other).status_code == 404
    assert server.get(URL, headers=owner).json() == [{"key": key}]
    assert server.delete(URL, params={"api_key": key}, headers=owner).status_code == 200
    assert server.get(URL, headers=owner).json() == []


def test_lists_hide_internal_fields(server):  # noqa: F811
    user = as_user(server)
    sessions = server.get("/api/v1/users/sessions/list", headers=user).json()
    assert sessions and not {"session_key", "user"} & set(sessions[0])
    user_id = server.get("/api/v1/users/me", headers=user).json()["id"]
    edit_id = server.post("/api/v1/editor/start?edit=false", headers=user).json()["token"]
    quiz = {**example_quiz, "public": True}
    assert server.post(f"/api/v1/editor/finish?edit_id={edit_id}", json=quiz, headers=user).status_code == 200
    quizzes = server.get(f"/api/v1/community/quizzes/{user_id}").json()
    assert quizzes and not {"questions", "user_id"} & set(quizzes[0])
