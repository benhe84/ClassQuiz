# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0


import pytest

from classquiz.db.models import QuizQuestionType
from classquiz.kahoot_importer import Kahoot
from classquiz.kahoot_importer.import_quiz import _download_image, convert_question
from classquiz.tests.conftest import KAHOOT

test_url = (
    "https://gist.githubusercontent.com/mawoka-myblock/b43f0d888a9e6a25806b3c73e63b658f/raw"
    "/134f135f99f8f385695304f739667c70b636386a/test-gist"
)


@pytest.mark.network
@pytest.mark.asyncio
async def test_download_image():
    assert await _download_image(test_url) == b"a"


def test_convert_all_question_types():
    questions = [convert_question(q) for q in Kahoot(**KAHOOT).questions]
    assert [q.type if q else None for q in questions] == [
        QuizQuestionType.ABCD,
        QuizQuestionType.ABCD,
        QuizQuestionType.CHECK,
        QuizQuestionType.VOTING,
        QuizQuestionType.ORDER,
        QuizQuestionType.TEXT,
        None,
        None,
        None,
    ]
    assert questions[0].question == "Which <b>one</b>?"
    assert questions[0].time == "20"
    # more answers than colors
    assert len(questions[0].answers) == 6
    assert [a.right for a in questions[1].answers] == [True, False]
