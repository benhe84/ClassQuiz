# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

import uuid

from classquiz.tests import example_quiz
from classquiz.tests.test_api_keys import as_user
from classquiz.tests.test_category import save
from classquiz.tests.test_regressions import server  # noqa: F401

QUIZ = "/api/v1/quiz"
SHARES = "/api/v1/shares"


def me(client, user) -> dict:
    return client.get("/api/v1/users/me", headers=user).json()


def share(client, owner, quiz_id, name, can_edit=False):
    return client.put(f"{SHARES}/{quiz_id}", json={"user": name, "can_edit": can_edit}, headers=owner)


def overview(client, user) -> list[dict]:
    return client.get(f"{QUIZ}/overview", headers=user).json()


def edit(client, user, quiz_id, title="Neuer Titel", params="", **changes):
    res = client.post(f"/api/v1/editor/start?edit=true&quiz_id={quiz_id}", headers=user)
    if res.status_code != 200:
        return res
    data = {**example_quiz, "public": False, "title": title, **changes}
    return client.post(f"/api/v1/editor/finish?edit_id={res.json()['token']}{params}", json=data, headers=user)


def test_only_use(server):  # noqa: F811
    owner, other, stranger = as_user(server), as_user(server), as_user(server)
    quiz_id = save(server, owner)
    urls = [f"{QUIZ}/get/{quiz_id}", f"{QUIZ}/get/public/{quiz_id}", f"{QUIZ}/sources/{quiz_id}"]
    urls += [f"/api/v1/eximport/{quiz_id}", f"/api/v1/eximport/excel/{quiz_id}"]
    assert all(server.get(url, headers=other).status_code == 404 for url in urls)

    assert share(server, owner, quiz_id, me(server, other)["username"]).status_code == 200
    assert [server.get(url, headers=other).status_code for url in urls] == [200] * len(urls)
    assert all(server.get(url, headers=stranger).status_code == 404 for url in urls)
    assert server.post(f"{QUIZ}/start/{quiz_id}?game_mode=kahoot", headers=other).status_code == 200
    assert [(q["access"], q["owner"]) for q in overview(server, other)] == [("use", me(server, owner)["username"])]
    assert overview(server, owner)[0]["share_count"] == 1 and overview(server, owner)[0]["access"] == "owner"

    assert edit(server, other, quiz_id).status_code == 404
    assert server.patch(f"{QUIZ}/category/{quiz_id}", json={"category": "x"}, headers=other).status_code == 404
    assert server.delete(f"{QUIZ}/delete/{quiz_id}", headers=other).status_code == 404
    assert server.get(f"{SHARES}/{quiz_id}", headers=other).status_code == 404
    assert share(server, other, quiz_id, me(server, stranger)["username"]).status_code == 404


def test_work_together(server):  # noqa: F811
    owner, other = as_user(server), as_user(server)
    quiz_id = save(server, owner)
    share(server, owner, quiz_id, me(server, other)["email"], can_edit=True)
    assert overview(server, other)[0]["access"] == "edit"

    res = edit(server, other, quiz_id, public=True)
    assert res.status_code == 200
    quiz = server.get(f"{QUIZ}/get/{quiz_id}", headers=owner).json()
    assert quiz["title"] == "Neuer Titel"
    assert quiz["public"] is False, "only the owner may publish a quiz"
    assert server.delete(f"{QUIZ}/delete/{quiz_id}", headers=other).status_code == 404

    # Both have opened the same state, the second one is warned
    known = f"&last_change={quiz['updated_at']}"
    assert edit(server, owner, quiz_id, "Erste", known).status_code == 200
    assert edit(server, other, quiz_id, "Zweite", known).status_code == 409
    assert server.get(f"{QUIZ}/get/{quiz_id}", headers=owner).json()["title"] == "Erste"
    assert edit(server, other, quiz_id, "Zweite").status_code == 200

    # Withdrawn while the editor is still open
    token = server.post(f"/api/v1/editor/start?edit=true&quiz_id={quiz_id}", headers=other).json()["token"]
    share(server, owner, quiz_id, me(server, other)["username"], can_edit=False)
    assert server.post(f"/api/v1/editor/finish?edit_id={token}", json=example_quiz, headers=other).status_code == 404


def test_stop_sharing(server):  # noqa: F811
    owner, one, two = as_user(server), as_user(server), as_user(server)
    quiz_id = save(server, owner)
    ids = [me(server, user)["id"] for user in (one, two)]
    for user in (one, two):
        share(server, owner, quiz_id, me(server, user)["username"])
    assert server.delete(f"{SHARES}/{quiz_id}/{ids[1]}", headers=one).status_code == 404
    assert server.delete(f"{SHARES}/{quiz_id}/{ids[0]}", headers=one).status_code == 200
    assert overview(server, one) == [] and len(overview(server, two)) == 1
    assert server.delete(f"{SHARES}/{quiz_id}/{ids[1]}", headers=owner).status_code == 200
    assert overview(server, two) == []


def test_wrong_names(server):  # noqa: F811
    owner = as_user(server)
    quiz_id = save(server, owner)
    assert share(server, owner, quiz_id, uuid.uuid4().hex).status_code == 422
    assert share(server, owner, quiz_id, me(server, owner)["username"]).status_code == 400


def test_duplicate(server):  # noqa: F811
    owner, other = as_user(server), as_user(server)
    quiz_id = save(server, owner, "Physik")
    url = f"{QUIZ}/duplicate/{quiz_id}"
    assert server.post(url, json={"title": "Kopie"}, headers=other).status_code == 404
    share(server, owner, quiz_id, me(server, other)["username"])
    copy = server.post(url, json={"title": "Kopie <script>x</script>"}, headers=other).json()["id"]
    quiz = server.get(f"{QUIZ}/get/{copy}", headers=other).json()
    original = server.get(f"{QUIZ}/get/{quiz_id}", headers=owner).json()
    assert quiz["questions"] == original["questions"] and quiz["category"] == "Physik"
    assert not quiz["public"] and "<script" not in quiz["title"]
    assert edit(server, other, copy).status_code == 200
    assert server.get(f"{QUIZ}/get/{quiz_id}", headers=owner).json()["title"] == original["title"]
