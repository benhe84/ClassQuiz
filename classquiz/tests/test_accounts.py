# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

import uuid
from urllib.parse import parse_qs, urlparse

import pytest

from classquiz.auth import check_api_key
from classquiz.helpers import accounts
from classquiz.routers import users
from classquiz.tests.test_api_keys import as_user
from classquiz.tests.test_regressions import PASSWORD, QUIZ, login_step, server, start_login  # noqa: F401

URL = "/api/v1/admin/users"


def me(client, headers) -> dict:
    return client.get("/api/v1/users/me", headers=headers).json()


@pytest.fixture
def admin(server, monkeypatch):  # noqa: F811
    headers = as_user(server)
    monkeypatch.setattr(accounts.settings, "admins", [me(server, headers)["username"]])
    return headers


def create(client, admin) -> tuple[str, str]:
    """Returns the username and the token to set the password."""
    name = uuid.uuid4().hex[:12]
    resp = client.post(URL, headers=admin, json={"username": name, "email": f"{name}@example.com"})
    assert resp.status_code == 200, resp.text
    return name, parse_qs(urlparse(resp.json()["link"]).query)["token"][0]


def find(client, admin, name: str) -> dict | None:
    return next((a for a in client.get(URL, headers=admin).json() if a["username"] == name), None)


def test_only_the_administration_has_access(server, admin):  # noqa: F811
    user = as_user(server)
    user_id = me(server, user)["id"]
    assert server.get("/api/v1/admin/status", headers=admin).json() == {"admin": True}
    assert server.get("/api/v1/admin/status", headers=user).json() == {"admin": False}
    assert server.get(URL, headers=user).status_code == 403
    assert server.get(URL).status_code == 401
    assert server.post(URL, headers=user, json={"username": "abcd", "email": "a@example.com"}).status_code == 403
    assert server.patch(f"{URL}/{user_id}", headers=user, json={"locked": True}).status_code == 403
    assert server.post(f"{URL}/{user_id}/password-link", headers=user).status_code == 403
    assert server.delete("/api/v1/admin/user/id", headers=user, params={"user_id": user_id}).status_code == 403


def test_oldest_account_is_the_administration_by_default(server):  # noqa: F811
    users_sorted = sorted(server.portal.call(accounts.User.objects.all), key=lambda u: u.created_at)
    assert server.portal.call(accounts.get_admin_ids) == {users_sorted[0].id}


def test_create_account_without_registration(server, admin, monkeypatch):  # noqa: F811
    monkeypatch.setattr(users.settings, "registration_disabled", True)
    name, token = create(server, admin)
    account = find(server, admin, name)
    assert account["verified"] and not account["locked"] and not account["is_admin"] and account["quizzes"] == 0
    assert "password" not in account
    resp = server.post("/api/v1/users/reset-password", json={"password": PASSWORD, "token": token})
    assert resp.status_code == 200
    assert login_step(server, start_login(server, f"{name}@example.com"), 1, "PASSWORD", PASSWORD).status_code == 200
    # Each link works once
    assert server.post("/api/v1/users/reset-password", json={"password": "x" * 9, "token": token}).status_code == 400
    again = {"username": name, "email": "other@example.com"}
    assert server.post(URL, headers=admin, json=again).status_code == 409
    for wrong in ({"username": "ab"}, {"username": "x" * 32}, {"email": "nothing"}):
        data = {"username": "abcdef", "email": "abcdef@example.com", **wrong}
        assert server.post(URL, headers=admin, json=data).status_code == 422


def test_locked_account_is_out_at_once(server, admin):  # noqa: F811
    user = as_user(server)
    data = me(server, user)
    key = server.post("/api/v1/users/api_keys", headers=user).json()["key"]
    assert server.portal.call(check_api_key, key)
    url = f"{URL}/{data['id']}"
    assert server.patch(url, headers=admin, json={"locked": True}).status_code == 200
    assert server.get("/api/v1/users/me", headers=user).status_code == 401
    assert server.portal.call(check_api_key, key) is None
    resp = login_step(server, start_login(server, data["email"]), 1, "PASSWORD", PASSWORD)
    assert resp.status_code == 403 and resp.json()["detail"] == "account locked"
    # A wrong password doesn't tell that the account is locked
    assert login_step(server, start_login(server, data["email"]), 1, "PASSWORD", "wrong").status_code == 401
    assert find(server, admin, data["username"])["locked"]
    assert server.patch(url, headers=admin, json={"locked": False}).status_code == 200
    assert login_step(server, start_login(server, data["email"]), 1, "PASSWORD", PASSWORD).status_code == 200


def test_delete_account_with_quizzes(server, admin):  # noqa: F811
    user, other = as_user(server), as_user(server)
    data = me(server, user)
    token = server.post("/api/v1/editor/start?edit=false", headers=user).json()["token"]
    quiz = {**QUIZ, "public": True}
    assert server.post(f"/api/v1/editor/finish?edit_id={token}", headers=user, json=quiz).status_code == 200
    quiz_id = server.get("/api/v1/quiz/overview", headers=user).json()[0]["id"]
    # A rating and a controller used to prevent the deletion
    for headers in (user, other):
        assert (
            server.post(f"/api/v1/community/rate/{quiz_id}", headers=headers, json={"type": "LIKE"}).status_code < 300
        )
    assert find(server, admin, data["username"])["quizzes"] == 1
    resp = server.delete("/api/v1/admin/user/id", headers=admin, params={"user_id": data["id"]})
    assert resp.status_code == 200, resp.text
    assert find(server, admin, data["username"]) is None
    assert server.get("/api/v1/users/me", headers=user).status_code == 401
    assert server.get(f"/api/v1/quiz/get/public/{quiz_id}").status_code == 404


def test_administration_can_not_lock_itself_out(server, admin, monkeypatch):  # noqa: F811
    user_id = me(server, admin)["id"]
    assert server.patch(f"{URL}/{user_id}", headers=admin, json={"locked": True}).status_code == 409
    assert server.delete("/api/v1/admin/user/id", headers=admin, params={"user_id": user_id}).status_code == 409
    # Without ADMINS, the next oldest account would take over
    monkeypatch.setattr(accounts.settings, "admins", [])

    async def ids():
        return {uuid.UUID(user_id)}

    monkeypatch.setattr(users, "get_admin_ids", ids)
    resp = server.request("DELETE", "/api/v1/users/me", headers=admin, json={"password": PASSWORD})
    assert resp.status_code == 409
