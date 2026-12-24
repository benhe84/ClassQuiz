# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

"""Tests for bugs which already happened once. They need the same services as test_server.py."""

import asyncio
import re
import uuid

import pyotp
import pytest
from fastapi.testclient import TestClient

from classquiz.db.models import AnswerData, AnswerDataList, RangeQuizAnswer, TextQuizAnswer
from classquiz.routers.results import get_percent_right
from classquiz.socket_server import add_answer, helpers
from classquiz.socket_server.helpers import check_range_question, check_text_question

PASSWORD = "geheim1234"
QUIZ = {
    "title": "Regression",
    "description": "",
    "public": False,
    "questions": [
        {
            "question": "2 + 2?",
            "time": "20",
            "type": "ABCD",
            "answers": [{"answer": "4", "right": True}, {"answer": "5", "right": False}],
        }
    ],
}


@pytest.fixture
def server(test_client):
    return test_client


def register(server: TestClient) -> tuple[str, dict]:
    """Creates a user and returns the email and the cookies."""
    name = uuid.uuid4().hex[:12]
    email = f"{name}@gmail.com"
    resp = server.post("/api/v1/users/create", json={"email": email, "password": PASSWORD, "username": name})
    assert resp.status_code == 200, resp.text
    return email, login(server, email).cookies


def start_login(server: TestClient, email: str) -> str:
    server.cookies.clear()
    return server.post("/api/v1/login/start", json={"email": email}).json()["session_id"]


def login_step(server: TestClient, session: str, step: int, auth_type: str, data: str):
    return server.post(f"/api/v1/login/step/{step}?session_id={session}", json={"auth_type": auth_type, "data": data})


def login(server: TestClient, email: str):
    resp = login_step(server, start_login(server, email), 1, "PASSWORD", PASSWORD)
    assert resp.status_code == 200
    server.cookies.clear()
    return resp


def request(server: TestClient, method: str, url: str, cookies=None, **kwargs):
    server.cookies.clear()
    if cookies:
        server.cookies.update(cookies)
    resp = server.request(method, url, **kwargs)
    server.cookies.clear()
    return resp


def create_quiz(server: TestClient, cookies, **changes) -> str:
    token = request(server, "POST", "/api/v1/editor/start?edit=false", cookies).json()["token"]
    resp = request(server, "POST", f"/api/v1/editor/finish?edit_id={token}", cookies, json={**QUIZ, **changes})
    assert resp.status_code == 200, resp.text
    return request(server, "GET", "/api/v1/quiz/overview", cookies).json()[0]["id"]


def test_second_factor_alone_is_not_enough(server):
    email, cookies = register(server)
    body = {"password": PASSWORD}
    secret = request(server, "POST", "/api/v1/users/2fa/totp", cookies, json=body).json()["secret"]
    request(server, "POST", "/api/v1/users/2fa/require_password", cookies, json={**body, "require_password": True})

    session = start_login(server, email)
    assert login_step(server, session, 2, "TOTP", pyotp.TOTP(secret).now()).status_code == 401
    assert login_step(server, session, 1, "PASSWORD", PASSWORD).status_code == 202
    assert login_step(server, session, 2, "TOTP", pyotp.TOTP(secret).now()).status_code == 200


def test_too_many_wrong_passwords(server):
    email, _ = register(server)
    session = start_login(server, email)
    codes = [login_step(server, session, 1, "PASSWORD", "falsch").status_code for _ in range(12)]
    assert codes == [401] * 10 + [429] * 2
    # a new session doesn't help
    assert login_step(server, start_login(server, email), 1, "PASSWORD", PASSWORD).status_code == 429


def test_private_quiz_is_private(server):
    _, owner = register(server)
    _, stranger = register(server)
    private = create_quiz(server, owner)
    for url in ("quiz/get/public/", "quiz/get/", "eximport/", "eximport/excel/"):
        assert request(server, "GET", f"/api/v1/{url}{private}", owner).status_code == 200, url
        assert request(server, "GET", f"/api/v1/{url}{private}", stranger).status_code == 404, url
        assert request(server, "GET", f"/api/v1/{url}{private}").status_code in (401, 404), url
    public = create_quiz(server, owner, public=True)
    assert request(server, "GET", f"/api/v1/quiz/get/public/{public}").status_code == 200


def test_quiz_overview(server):
    _, cookies = register(server)
    create_quiz(server, cookies)
    overview = request(server, "GET", "/api/v1/quiz/overview", cookies).json()
    assert len(overview) == 1
    assert overview[0]["question_count"] == 1
    assert overview[0]["last_played"] is None
    assert "questions" not in overview[0]


def test_quiztivity_can_only_be_deleted_by_its_owner(server):
    _, owner = register(server)
    _, stranger = register(server)
    data = {"title": "Arbeitsblatt", "pages": []}
    quiztivity = request(server, "POST", "/api/v1/quiztivity/create", owner, json=data).json()["id"]
    url = f"/api/v1/quiztivity/{quiztivity}"
    assert request(server, "DELETE", url).status_code == 401
    assert request(server, "DELETE", url, stranger).status_code == 404
    assert request(server, "DELETE", url, owner).status_code == 200


def test_simultaneous_answers_are_all_stored(server):
    pin = uuid.uuid4().hex

    async def answer_at_once():
        def answer(name):
            return AnswerData(username=name, answer="4", right=True, time_taken=1.5, score=900)

        counts = await asyncio.gather(*[add_answer(pin, 0, answer(f"player {i}")) for i in range(30)])
        assert sorted(counts) == list(range(1, 31))
        assert await add_answer(pin, 0, answer("player 3")) is None
        return await AnswerDataList.get_redis_or_empty(pin, 0)

    assert len(server.portal.call(answer_at_once)) == 30


@pytest.mark.parametrize(
    "answer,case_sensitive,expected",
    [
        ("print ", False, True),
        (" PRINT", False, True),
        ("PRINT", True, False),
        (" print", True, True),
        ("", False, False),
    ],
)
def test_text_answers_ignore_spaces(answer, case_sensitive, expected):
    assert check_text_question(answer, [TextQuizAnswer(answer="print", case_sensitive=case_sensitive)]) is expected


def test_captcha_is_checked(server, monkeypatch):
    requests = []

    class Response:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            pass

        async def json(self, **_):
            return {"success": requests[-1]["response"] == "valid"}

    def post(_self, _url, data):
        requests.append(data)
        return Response()

    async def check(token):
        return await helpers.check_captcha(token)

    assert server.portal.call(check, None) is True  # no provider is configured
    monkeypatch.setattr(helpers.settings, "hcaptcha_key", "secret")
    monkeypatch.setattr(helpers.aiohttp.ClientSession, "post", post)
    assert server.portal.call(check, None) is False
    assert server.portal.call(check, "invalid") is False
    assert server.portal.call(check, "valid") is True
    assert requests[-1] == {"response": "valid", "secret": "secret"}


@pytest.mark.parametrize(
    "browser,subject", [("de-DE,de;q=0.9", "Passwort zurücksetzen"), ("en", "Reset your password")]
)
def test_reset_link_works_only_once(server, sent_mails, browser, subject):
    email, _ = register(server)
    request(
        server, "POST", "/api/v1/users/forgot-password", json={"email": email}, headers={"Accept-Language": browser}
    )
    mail = sent_mails[-1]
    assert mail["To"] == email
    assert mail["Subject"] == subject
    token = re.search(r"token=([0-9a-f]+)", mail.get_body(("plain",)).get_content())[1]
    assert token in mail.get_body(("html",)).get_content()
    body = {"token": token, "password": "neues-passwort"}
    assert request(server, "POST", "/api/v1/users/reset-password", json=body).status_code == 200
    assert request(server, "POST", "/api/v1/users/reset-password", json=body).status_code == 400


def test_excel_import_does_not_change_other_quizzes(server):
    _, cookies = register(server)
    quiz = create_quiz(server, cookies, description="Beschreibung")
    excel = request(server, "GET", f"/api/v1/eximport/excel/{quiz}", cookies).content
    resp = request(server, "POST", "/api/v1/quiz/excel-import", cookies, files={"file": ("quiz.xlsx", excel)})
    assert resp.status_code == 200, resp.text
    overview = request(server, "GET", "/api/v1/quiz/overview", cookies).json()
    assert [q["question_count"] for q in overview] == [1, 1]


def test_percent_right_ignores_votings():
    questions = [{"type": "ABCD"}, {"type": "VOTING"}]
    assert get_percent_right(questions, [[{"right": True}, {"right": False}], [{"right": False}]]) == 50
    assert get_percent_right(questions[1:], [[{"right": False}]]) is None


def test_wrong_number_is_a_wrong_answer():
    answers = RangeQuizAnswer(min=0, max=10, min_correct=4, max_correct=6)
    assert [check_range_question(a, answers) for a in ("5", "7", "", "x")] == [True, False, False, False]
