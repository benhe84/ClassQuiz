# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0

import uuid

import pytest

from classquiz.helpers import pixabay as helper
from classquiz.routers import pixabay
from classquiz.tests.conftest import PNG
from classquiz.tests.test_regressions import register, server  # noqa: F401

# All fields of the documentation from December 2026, "collections" is no longer among them
HIT = {
    "id": 195893,
    "pageURL": "https://pixabay.com/en/blossom-bloom-flower-195893/",
    "type": "photo",
    "tags": "blossom, bloom, flower",
    "previewURL": "https://cdn.pixabay.com/photo/2013/10/15/09/12/flower-195893_150.jpg",
    "webformatURL": "https://pixabay.com/get/35bbf209e13e39d2_640.jpg",
    "largeImageURL": "https://pixabay.com/get/ed6a99fd0a76647_1280.jpg",
    "views": 7671,
    "likes": 5,
    "user_id": 48777,
    "user": "Josch13",
}


@pytest.fixture
def answer(monkeypatch):
    """Replaces the connection to Pixabay, the entries can be changed by a test."""
    state = {"status": 200, "text": "", "hits": [HIT], "requests": []}

    class Response:
        status = property(lambda self: state["status"])
        headers = {"Content-Type": "image/png"}

        def __init__(self, url, params):
            state["requests"].append((url, params))

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return None

        async def json(self):
            return {"total": 1, "totalHits": 1, "hits": state["hits"]}

        async def text(self):
            return state["text"]

        async def read(self):
            return PNG

    class Session:
        def __init__(self, **_):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *_):
            return None

        def get(self, url, params=None):
            return Response(url, params)

    monkeypatch.setattr(helper, "ClientSession", Session)
    monkeypatch.setattr(pixabay.settings, "pixabay_api_key", "key")
    return state


@pytest.fixture
def client(server):  # noqa: F811
    _, cookies = register(server)
    server.cookies.clear()
    # The cookies are only sent over https, so they are set as a header
    server.headers["Cookie"] = "; ".join(f"{name}={value}" for name, value in cookies.items())
    yield server
    del server.headers["Cookie"]


def search(client, word=None):
    return client.get("/api/v1/pixabay/images", params={"query": word or uuid.uuid4().hex, "lang": "de"})


def test_search_with_current_fields(client, answer):
    word = uuid.uuid4().hex
    res = search(client, word)
    assert res.status_code == 200
    assert res.json()["hits"][0]["user"] == "Josch13"
    params = answer["requests"][0][1]
    assert params["lang"] == "de" and params["safesearch"] == "true" and "" not in params.values()
    assert search(client, word).status_code == 200
    assert len(answer["requests"]) == 1, "results have to be cached"


@pytest.mark.parametrize(
    "status, text, expected",
    [(429, "API rate limit exceeded", 429), (400, "[ERROR 400] Invalid or missing API key", 424), (500, "", 502)],
)
def test_errors_are_passed_on(client, answer, status, text, expected):
    answer.update(status=status, text=text)
    assert search(client).status_code == expected


@pytest.mark.parametrize("key", [None, ""])
def test_missing_key(client, answer, monkeypatch, key):
    monkeypatch.setattr(pixabay.settings, "pixabay_api_key", key)
    assert search(client).status_code == 423
    assert client.post("/api/v1/pixabay/save?id=1").status_code == 423


def test_save(client, answer):
    res = client.post("/api/v1/pixabay/save?id=195893")
    assert res.status_code == 200
    assert client.get(f"/api/v1/storage/download/{res.json()['id']}").content == PNG
    answer["hits"] = []
    assert client.post("/api/v1/pixabay/save?id=1").status_code == 404
