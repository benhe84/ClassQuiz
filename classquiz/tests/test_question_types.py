# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

import json

import pytest
from pydantic import ValidationError

from classquiz.db.models import GapQuizAnswer, MatchQuizAnswer, QuizQuestion, VotingQuizAnswer
from classquiz.socket_server.helpers import check_gap_question, check_match_question, hide_solution
from classquiz.socket_server.models import ReturnQuestion, SubmitAnswerDataOrderType
from classquiz.tests.test_api_keys import as_user
from classquiz.tests.test_regressions import server  # noqa: F401

PAIRS = [{"answer": "Haut", "match": "Tastsinn"}, {"answer": "Auge", "match": "Sehsinn"}]
GAPS = {"text": "Die [[Haut|Epidermis]] fühlt,\n    das [[Auge]] sieht.", "word_bank": True, "wrong_words": ["Ohr"]}


def question(question_type: str, answers, **kwargs) -> QuizQuestion:
    return QuizQuestion.model_validate_json(
        json.dumps({"question": "?", "time": "20", "type": question_type, "answers": answers, **kwargs})
    )


def given(*words: str) -> list[SubmitAnswerDataOrderType]:
    return [SubmitAnswerDataOrderType(answer=word) for word in words]


def test_types_of_answers():
    assert isinstance(question("MATCH", PAIRS).answers[0], MatchQuizAnswer)
    assert isinstance(question("GAP", GAPS).answers, GapQuizAnswer)
    assert isinstance(question("ORDER", [{"answer": "a", "color": None, "id": 1}]).answers[0], VotingQuizAnswer)
    for wrong in (("MATCH", [{"answer": "a"}]), ("GAP", {"text": "no gap"}), ("GAP", PAIRS)):
        with pytest.raises(ValidationError):
            question(*wrong)


@pytest.mark.parametrize(
    "question_type, answers", [("MATCH", PAIRS), ("GAP", GAPS), ("GAP", {**GAPS, "word_bank": False})]
)
def test_players_do_not_get_the_solution(question_type, answers):
    q = question(question_type, answers)
    data = ReturnQuestion(**{**q.model_dump(), "answers": hide_solution(q)}).model_dump()["answers"]
    if question_type == "MATCH":
        assert data["terms"] == ["Haut", "Auge"] and sorted(data["options"]) == ["Sehsinn", "Tastsinn"]
        return
    assert data["parts"] == ["Die ", " fühlt,\n    das ", " sieht."]
    if answers["word_bank"]:
        assert sorted(data["words"]) == ["Auge", "Haut", "Ohr"]
    else:
        assert data["words"] is None and "Haut" not in json.dumps(data)


def test_text_solution_is_not_sent():
    q = question("TEXT", [{"answer": "geheim", "case_sensitive": False}])
    assert "geheim" not in ReturnQuestion(**{**q.model_dump(), "answers": hide_solution(q)}).model_dump_json()


def test_match_is_rated_pair_by_pair():
    pairs = question("MATCH", PAIRS).answers
    assert check_match_question(given("Tastsinn", "Sehsinn"), pairs) == (1, "Haut: Tastsinn; Auge: Sehsinn")
    assert check_match_question(given("Tastsinn", ""), pairs) == (0.5, "Haut: Tastsinn; Auge: –")
    assert check_match_question(given("Sehsinn", "Tastsinn"), pairs)[0] == 0
    assert check_match_question(None, pairs)[0] == 0


def test_gaps_are_rated_one_by_one():
    gaps = question("GAP", GAPS).answers
    assert check_gap_question(given("epidermis ", "Auge"), gaps) == (1, "epidermis; Auge")
    assert check_gap_question(given("", "auge", "Haut"), gaps) == (0.5, "–; auge")
    strict = question("GAP", {**GAPS, "case_sensitive": True}).answers
    assert check_gap_question(given("epidermis", "Auge"), strict)[0] == 0.5
    # Brackets of a list next to a gap belong to the text
    code = question("GAP", {"text": "x = liste[[[0]]]"}).answers
    assert code.get_parts() == ["x = liste[", "]"] and code.get_solutions() == [["0"]]


def test_code_and_special_characters_survive_saving(server):  # noqa: F811
    user = as_user(server)
    code = "for i in range(3):\n\tif i < 2:\n        print(i)  \n"
    quiz = {
        "title": "Code",
        "description": "",
        "public": False,
        "questions": [
            {
                "question": "Was gibt $\\frac{1}{2} &lt; 1$ aus?",
                "time": "20",
                "type": "ABCD",
                "code": code,
                "answers": [{"answer": "if a<b and c>d", "right": True}, {"answer": "<p>", "right": False}],
            },
            {"question": "Ordne zu", "time": "20", "type": "MATCH", "answers": PAIRS},
            {"question": "Fülle aus", "time": "20", "type": "GAP", "answers": {**GAPS, "wrong_words": ["Ohr", " "]}},
        ],
    }
    token = server.post("/api/v1/editor/start?edit=false", headers=user).json()["token"]
    resp = server.post(f"/api/v1/editor/finish?edit_id={token}", headers=user, json=quiz)
    assert resp.status_code == 200, resp.text
    quiz_id = server.get("/api/v1/quiz/overview", headers=user).json()[0]["id"]
    saved = server.get(f"/api/v1/quiz/get/{quiz_id}", headers=user).json()["questions"]
    assert saved[0]["code"] == "for i in range(3):\n    if i < 2:\n        print(i)"
    assert saved[0]["question"] == quiz["questions"][0]["question"]
    assert [a["answer"] for a in saved[0]["answers"]] == ["if a<b and c>d", "<p>"]
    assert saved[1]["answers"] == PAIRS
    assert saved[2]["answers"]["text"] == GAPS["text"] and saved[2]["answers"]["wrong_words"] == ["Ohr"]
    # Every place which reads the questions has to know the new types
    export = server.get(f"/api/v1/eximport/excel/{quiz_id}", headers=user)
    assert export.status_code == 200, export.text
    start = server.post(
        f"/api/v1/quiz/start/{quiz_id}?game_mode=normal&captcha_enabled=False&randomize_answers=True", headers=user
    )
    assert start.status_code == 200, start.text
    key = server.post("/api/v1/users/api_keys", headers=user).json()["key"]
    pin = start.json()["game_pin"]
    live = server.get("/api/v1/live/", params={"game_pin": pin, "api_key": key})
    assert live.status_code in (200, 404), live.text  # 404: nobody has opened the lobby
