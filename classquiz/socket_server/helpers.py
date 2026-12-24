# SPDX-FileCopyrightText: 2025 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0
import random

import aiohttp
from classquiz.config import settings
from classquiz.db.models import (
    PlayGame,
    QuizQuestion,
    MatchQuizAnswer,
    GapQuizAnswer,
    QuizQuestionType,
    TextQuizAnswer,
    ABCDQuizAnswer,
    VotingQuizAnswer,
    RangeQuizAnswer,
    AnswerDataList,
)
from classquiz.socket_server.models import SubmitAnswerData
from .models import SubmitAnswerDataOrderType

settings = settings()


HCAPTCHA_VERIFY_URL = "https://api.hcaptcha.com/siteverify"
RECAPTCHA_VERIFY_URL = "https://www.google.com/recaptcha/api/siteverify"


async def check_captcha(captcha_data: str | None) -> bool:
    """Asks the captcha provider whether the token is valid. Without a configured provider, everyone may pass."""
    if settings.hcaptcha_key:
        url, secret = HCAPTCHA_VERIFY_URL, settings.hcaptcha_key
    elif settings.recaptcha_key:
        url, secret = RECAPTCHA_VERIFY_URL, settings.recaptcha_key
    else:
        return True
    if not captcha_data:
        return False
    try:
        async with (
            aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session,
            session.post(url, data={"response": captcha_data, "secret": secret}) as resp,
        ):
            return (await resp.json(content_type=None)).get("success") is True
    except (aiohttp.ClientError, TimeoutError, ValueError, AttributeError) as e:
        print("Captcha could not be verified:", repr(e))
        return False


def hide_solution(question: QuizQuestion) -> dict | list | None:
    """The answers for the devices of the players, or None if they already contain no solution."""
    answers = question.answers
    if question.type == QuizQuestionType.TEXT:
        return []
    if question.type == QuizQuestionType.MATCH:
        options = [a.match for a in answers]
        random.shuffle(options)
        return {"terms": [a.answer for a in answers], "options": options}
    if question.type == QuizQuestionType.GAP:
        words = None
        if answers.word_bank:
            words = [solutions[0] for solutions in answers.get_solutions()] + answers.wrong_words
            random.shuffle(words)
        return {"parts": answers.get_parts(), "words": words, "is_code": answers.is_code}
    return None


def check_answer(game_data: PlayGame, data: SubmitAnswerData) -> tuple[bool | float, str]:
    """Returns whether the answer is right (or which share of it, if it has several parts) and the answer as a text."""
    q_i = int(float(data.question_index))
    q_type = game_data.questions[q_i].type
    q_answers = game_data.questions[q_i].answers
    q_answer = data.answer
    if q_type == QuizQuestionType.ABCD:
        return (check_abcd_question(q_answer, q_answers), data.answer)
    elif q_type == QuizQuestionType.RANGE:
        return (
            check_range_question(q_answer, q_answers),
            q_answer,
        )
    elif q_type == QuizQuestionType.VOTING:
        return (False, q_answer)
    elif q_type == QuizQuestionType.ORDER:
        return check_order_question(data.complex_answer, q_answer, q_answers)
    elif q_type == QuizQuestionType.TEXT:
        return (
            check_text_question(q_answer, q_answers),
            q_answer,
        )

    elif q_type == QuizQuestionType.MATCH:
        return check_match_question(data.complex_answer, q_answers)
    elif q_type == QuizQuestionType.GAP:
        return check_gap_question(data.complex_answer, q_answers)
    elif q_type == QuizQuestionType.CHECK:
        return (
            check_check_question(q_answer, q_answers),
            q_answer,
        )
    else:
        return (False, q_answer)
    return (False, q_answer)


def check_abcd_question(answer: str, answers: ABCDQuizAnswer) -> bool:
    for a in answers:
        if a.answer == answer and a.right:
            return True
    return False


def check_range_question(answer: str, answers: RangeQuizAnswer) -> bool:
    try:
        return answers.min_correct <= int(float(answer)) <= answers.max_correct
    except ValueError:
        return False


def check_order_question(
    complex_answer: list[SubmitAnswerDataOrderType] | None,
    answer: str,
    answers: list[VotingQuizAnswer],
) -> (bool, str):
    if complex_answer is None:
        return (False, answer)
    correct_answers = [{"answer": a.answer} for a in answers]
    submitted_answers = [{"answer": a.answer} for a in complex_answer]
    answer_str = ", ".join(a["answer"] for a in submitted_answers)
    is_correct = submitted_answers == correct_answers
    return is_correct, answer_str


NO_ANSWER = "–"


def _get_given(complex_answer: list[SubmitAnswerDataOrderType] | None, count: int) -> list[str]:
    given = [a.answer[:300].strip() for a in (complex_answer or [])[:count]]
    return given + [""] * (count - len(given))


def check_match_question(
    complex_answer: list[SubmitAnswerDataOrderType] | None, answers: list[MatchQuizAnswer]
) -> tuple[float, str]:
    """The players send one explanation for each term, in the order of the terms."""
    given = _get_given(complex_answer, len(answers))
    right = sum(match == a.match.strip() for match, a in zip(given, answers))
    return right / len(answers), "; ".join(f"{a.answer}: {match or NO_ANSWER}" for match, a in zip(given, answers))


def check_gap_question(
    complex_answer: list[SubmitAnswerDataOrderType] | None, answers: GapQuizAnswer
) -> tuple[float, str]:
    gaps = answers.get_solutions()
    given = _get_given(complex_answer, len(gaps))
    right = sum(
        check_text_question(
            word, [TextQuizAnswer(answer=s, case_sensitive=answers.case_sensitive) for s in solutions if word]
        )
        for word, solutions in zip(given, gaps)
    )
    return right / len(gaps), "; ".join(word or NO_ANSWER for word in given)


def check_text_question(answer: str, answers: list[TextQuizAnswer]) -> bool:
    # Phone keyboards like to add spaces, so these don't make an answer wrong
    answer = " ".join(answer.split())
    for q in answers:
        solution = " ".join(q.answer.split())
        if answer == solution or (not q.case_sensitive and answer.lower() == solution.lower()):
            return True
    return False


def check_check_question(answer: str, answers: list[ABCDQuizAnswer]) -> bool:
    correct_string = ""
    for i, a in enumerate(answers):
        if a.right:
            correct_string += str(i)
    return bool(correct_string == answer)


async def has_already_answered(game_pin: str, q_index: int, username: str) -> bool:
    answers = await AnswerDataList.get_redis_or_empty(game_pin, q_index)
    if answers is None:
        return False
    else:
        answers = list(filter(lambda a: a.username == username, answers.root))
        return len(answers) > 0
