# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

"""
The tests need an empty PostgreSQL database, Redis and MeiliSearch, but no internet.
Tests which talk to other websites are marked with "network" and only run with RUN_NETWORK_TESTS=1.
"""

import os

import pytest
from email_validator import EmailUndeliverableError, validate_email

from classquiz import emails
from classquiz.kahoot_importer import Kahoot, get as kahoot_get, import_quiz
from classquiz.routers import users
from classquiz.tests import test_client  # noqa: F401

PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360f8cff01f000500"
    "01ff89993d1d0000000049454e44ae426082"
)


def pytest_configure(config):
    config.addinivalue_line("markers", "network: needs a connection to the internet")
    config.addinivalue_line("markers", "order: order of the tests")


def pytest_collection_modifyitems(items):
    if os.environ.get("RUN_NETWORK_TESTS"):
        return
    for item in items:
        if "network" in item.keywords:
            item.add_marker(pytest.mark.skip(reason="needs the internet, set RUN_NETWORK_TESTS=1"))


@pytest.fixture(autouse=True)
def fake_dns(monkeypatch):
    """The domain of an email is usually looked up in the DNS."""

    def validate(email: str):
        if email.endswith(".ghsxd"):
            raise EmailUndeliverableError("The domain name does not exist.")
        return validate_email(email, check_deliverability=False)

    monkeypatch.setattr(users, "validate_email", validate)


@pytest.fixture(autouse=True)
def sent_mails(monkeypatch) -> list:
    mails = []
    monkeypatch.setattr(emails, "_send_mail", mails.append)
    return mails


KAHOOT_ID = "1f95eb0b-fcf4-4db2-879b-5418ef75116b"
KAHOOT = {
    "title": "Imported quiz",
    "description": "",
    "cover": "https://example.com/cover.png",
    "questions": [
        {
            "type": "quiz",
            "question": "Which <b>one</b>?",
            "time": 20000,
            "image": "https://example.com/image.png",
            "choices": [{"answer": str(i), "correct": i == 0} for i in range(6)],
        },
        {
            "type": "quiz",
            "question": "True?",
            "time": 5000,
            "choices": [{"answer": "Yes", "correct": True}, {"answer": "No"}],
        },
        {
            "type": "multiple_select_quiz",
            "question": "Which ones?",
            "time": 20000,
            "choices": [{"answer": "a", "correct": True}, {"answer": "b", "correct": True}, {"answer": "c"}],
        },
        {"type": "survey", "question": "Opinion?", "time": 20000, "choices": [{"answer": "a"}, {"answer": "b"}]},
        {"type": "jumble", "question": "Order", "time": 60000, "choices": [{"answer": "1"}, {"answer": "2"}]},
        {"type": "open_ended", "question": "Text", "time": 20000, "choices": [{"answer": "print", "correct": True}]},
        {"type": "content", "title": "Just a slide"},
        {"type": "word_cloud", "question": "Words?", "time": 20000},
        {
            "type": "quiz",
            "question": "Images",
            "time": 20000,
            "choices": [{"image": {}, "correct": True}, {"image": {}}],
        },
    ],
}


@pytest.fixture
def fake_kahoot(monkeypatch):
    """Answers like Kahoot, but without a request."""

    async def get(game_id: str):
        if game_id != KAHOOT_ID:
            return 404
        return kahoot_get._Response(kahoot=Kahoot(**KAHOOT))

    async def download(_url: str) -> bytes:
        return PNG

    monkeypatch.setattr(import_quiz, "get_quiz", get)
    monkeypatch.setattr(import_quiz, "_download_image", download)
