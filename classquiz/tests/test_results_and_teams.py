# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

import uuid
from datetime import datetime, timedelta

from classquiz.db.models import GamePlayer, GameResults, PlayGame, StorageItem
from classquiz.config import redis
from classquiz.helpers.anonymize import anonymize_old_results
from classquiz.socket_server.teams import get_team_scores, join_team, leave_team, shuffle_teams
from classquiz.tests.conftest import PNG
from classquiz.tests.test_api_keys import as_user
from classquiz.tests.test_category import save
from classquiz.tests.test_pixabay import answer, client  # noqa: F401
from classquiz.tests.test_regressions import server  # noqa: F401

RESULTS = "/api/v1/results"


def add_result(client, user, days_ago: int) -> str:  # noqa: F811
    quiz_id = save(client, user, "Physik")
    quiz = client.get(f"/api/v1/quiz/get/{quiz_id}", headers=user).json()
    result_id = uuid.uuid4()

    def given(name, right):
        return {"username": name, "answer": "x", "right": right, "time_taken": 1.0, "score": 10}

    async def create():
        await GameResults(
            id=result_id,
            quiz=uuid.UUID(quiz_id),
            user=user_id,
            timestamp=datetime.now() - timedelta(days=days_ago),
            player_count=2,
            answers=[[given("Mira", True), given("Emil", False)] for _ in quiz["questions"]],
            player_scores={"Mira": "20", "Emil": "0"},
            custom_field_data={"Mira": "Mira Muster"},
            title="Test",
            description="",
            questions=quiz["questions"],
            teams={"Mira": 0, "Emil": 1},
        ).save()

    user_id = uuid.UUID(client.get("/api/v1/users/me", headers=user).json()["id"])
    client.portal.call(create)
    return str(result_id)


def test_nicknames_disappear_after_14_days(server):  # noqa: F811
    user = as_user(server)
    old, new = add_result(server, user, 15), add_result(server, user, 13)
    assert server.get(f"{RESULTS}/{new}", headers=user).json()["anonymize_date"]
    assert server.portal.call(anonymize_old_results) >= 1
    assert server.portal.call(anonymize_old_results) == 0

    res = server.get(f"{RESULTS}/{old}", headers=user)
    assert "Mira" not in res.text and "Emil" not in res.text
    data = res.json()
    assert data["anonymize_date"] is None
    names = [a["username"] for a in data["answers"][0]]
    assert sorted(names) == ["Person 1", "Person 2"]
    # The data of one person still belongs together
    assert data["player_scores"][names[0]] == "20" and data["teams"][names[0]] == 0
    assert all([a["username"] for a in question] == names for question in data["answers"])
    assert data["anonymized"] and "Mira" in server.get(f"{RESULTS}/{new}", headers=user).text
    assert server.get(f"{RESULTS}/export/{old}", headers=user).content[:2] == b"PK"


def test_delete_result(server):  # noqa: F811
    user, stranger = as_user(server), as_user(server)
    result = add_result(server, user, 0)
    assert server.delete(f"{RESULTS}/{result}", headers=stranger).status_code == 404
    assert server.delete(f"{RESULTS}/{result}", headers=user).status_code == 200
    assert server.get(f"{RESULTS}/{result}", headers=user).status_code == 404


def test_repeat_questions(server):  # noqa: F811
    user, stranger = as_user(server), as_user(server)
    url = f"{RESULTS}/{add_result(server, user, 0)}/quiz"
    data = {"title": "Wiederholung", "questions": [0]}
    assert server.post(url, json=data, headers=stranger).status_code == 404
    assert server.post(url, json={**data, "questions": []}, headers=user).status_code == 400
    assert server.post(url, json={**data, "questions": [99]}, headers=user).status_code == 400
    quiz_id = server.post(url, json=data, headers=user).json()["id"]
    quiz = server.get(f"/api/v1/quiz/get/{quiz_id}", headers=user).json()
    assert len(quiz["questions"]) == 1 and quiz["category"] == "Physik"


def make_game(teams: int) -> PlayGame:
    ids = {name: uuid.uuid4() for name in ("quiz_id", "user_id", "game_id")}
    return PlayGame(**ids, description="", title="", questions=[], game_pin=uuid.uuid4().hex, teams=teams)


def test_teams(server):  # noqa: F811
    async def check():
        game = make_game(3)
        names = [f"P{i}" for i in range(16)]
        for name in names:
            await GamePlayer(username=name, sid=name).to_player_stack(game.game_pin)
        teams = {name: await join_team(game, name) for name in names}
        assert sorted(list(teams.values()).count(i) for i in range(3)) == [5, 5, 6]
        assert await join_team(game, "P0") == teams["P0"]
        await leave_team(game.game_pin, "P0")
        await redis.srem(f"game_session:{game.game_pin}:players", GamePlayer(username="P0", sid="P0").model_dump_json())
        mixed = await shuffle_teams(game)
        assert sorted(list(mixed.values()).count(i) for i in range(3)) == [5, 5, 5]
        # One person of a team of five gets 1000 points
        await redis.hset(f"game_session:{game.game_pin}:player_scores", "P1", 1000)
        scores = await get_team_scores(game)
        assert scores[mixed["P1"]] == {"team": mixed["P1"], "size": 5, "score": 200}
        assert sum(s["score"] for s in scores) == 200
        assert await join_team(make_game(0), "x") is None

    server.portal.call(check)


def test_source_of_pixabay_images(client, answer):  # noqa: F811
    image = client.post("/api/v1/pixabay/save?id=195893").json()
    source = image["source"]
    assert source["author"] == "Josch13" and source["author_url"].endswith("/users/Josch13-48777/")
    token = client.post("/api/v1/editor/start?edit=false").json()["token"]
    question = {"question": "Was?", "time": "20", "type": "ABCD", "image": image["id"]}
    question["answers"] = [{"answer": "a", "right": True}, {"answer": "b", "right": False}]
    quiz = {"title": "Bilder", "description": "", "public": False, "questions": [question], "cover_image": image["id"]}
    res = client.post(f"/api/v1/editor/finish?edit_id={token}", json=quiz)
    assert res.status_code == 200, res.text
    quiz_id = client.get("/api/v1/quiz/overview").json()[0]["id"]
    sources = client.get(f"/api/v1/quiz/sources/{quiz_id}").json()
    assert [(s["place"], s["question"]) for s in sources] == [("cover", None), ("question", 0)]
    assert all(s["source"] == source for s in sources)


def test_copies_get_their_own_files(server):  # noqa: F811
    owner, other = as_user(server), as_user(server)
    headers = {**owner, "Content-Type": "image/png"}
    image = server.post("/api/v1/storage/raw", content=PNG, headers=headers).json()["id"]
    source = {key: "https://example.com" for key in ("title_url", "author_url", "license_url")}
    source |= {"media": "photo", "title": "t", "author": "a", "license": "l"}

    async def set_source():
        await (await StorageItem.objects.get(id=uuid.UUID(image))).update(source=source)

    server.portal.call(set_source)
    token = server.post("/api/v1/editor/start?edit=false", headers=owner).json()["token"]
    question = {"question": "Was?", "time": "20", "type": "TEXT", "image": image}
    question["answers"] = [{"answer": "a", "case_sensitive": False}]
    quiz = {"title": "Bilder", "description": "", "public": True, "questions": [question]}
    server.post(f"/api/v1/editor/finish?edit_id={token}", json=quiz, headers=owner)
    quiz_id = server.get("/api/v1/quiz/overview", headers=owner).json()[0]["id"]

    copy = server.post(f"/api/v1/quiz/duplicate/{quiz_id}", json={"title": "Kopie"}, headers=other).json()["id"]
    new_image = server.get(f"/api/v1/quiz/get/{copy}", headers=other).json()["questions"][0]["image"]
    assert uuid.UUID(new_image) != uuid.UUID(image)
    assert server.delete(f"/api/v1/storage/meta/{image}", headers=owner).status_code == 200
    assert server.get(f"/api/v1/storage/download/{new_image}").content == PNG
    assert server.get(f"/api/v1/quiz/sources/{copy}", headers=other).json()[0]["source"] == source
