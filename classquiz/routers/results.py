# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0


import json
import urllib.parse
from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from classquiz.auth import get_current_user
from classquiz.db import database
from classquiz.db.models import User, GameResults, OnlyId, QuizQuestionType
from classquiz.helpers import generate_spreadsheet
from classquiz.helpers.anonymize import get_anonymize_date
from classquiz.helpers.copy_quiz import create_copy

router = APIRouter()


@router.get("/list")
async def list_game_results(
    user: User = Depends(get_current_user),
) -> list[GameResults]:
    results = (
        await GameResults.objects.select_related(GameResults.quiz)
        .order_by(GameResults.timestamp.desc())
        .all(user=user.id)
    )
    return results


class ResultOverviewItem(BaseModel):
    id: UUID
    title: str
    timestamp: datetime
    player_count: int
    note: str | None
    percent_right: int | None


def get_percent_right(questions: list[dict], answers: list[list[dict]]) -> int | None:
    """Share of right answers. Votings and slides have no right answer, so they don't count."""
    without_solution = (QuizQuestionType.VOTING.value, QuizQuestionType.SLIDE.value)
    rated = [
        answer["right"]
        for question, given in zip(questions, answers)
        if question.get("type") not in without_solution
        for answer in given
    ]
    return round(sum(rated) / len(rated) * 100) if rated else None


@router.get("/overview")
async def get_results_overview(user: User = Depends(get_current_user)) -> list[ResultOverviewItem]:
    """All results without the single answers, so that the list stays small."""
    rows = await database.fetch_all(
        """
        SELECT id, title, timestamp, player_count, note, answers, questions
        FROM game_results WHERE "user" = :user_id ORDER BY timestamp DESC
        """,
        {"user_id": user.id.hex},
    )
    return [
        ResultOverviewItem(
            **{key: row[key] for key in ("id", "title", "timestamp", "player_count", "note")},
            percent_right=get_percent_right(json.loads(row["questions"]), json.loads(row["answers"])),
        )
        for row in rows
    ]


@router.get("/list/{quiz_id}")
async def get_results_by_quiz(quiz_id: UUID, user: User = Depends(get_current_user)) -> list[GameResults]:
    res = await GameResults.objects.all(user=user.id, quiz=quiz_id)
    if res is None:
        raise HTTPException(status_code=404, detail="Game Result not found")
    else:
        return res


@router.get("/{game_id}")
async def get_game_result(game_id: UUID, user: User = Depends(get_current_user)) -> dict:
    res = await GameResults.objects.select_related(GameResults.quiz).get_or_none(user=user.id, id=game_id)
    if res is None:
        raise HTTPException(status_code=404, detail="Game Result not found")
    return {**res.model_dump(mode="json"), "anonymize_date": get_anonymize_date(res)}


@router.delete("/{game_id}")
async def delete_game_result(game_id: UUID, user: User = Depends(get_current_user)) -> None:
    res = await GameResults.objects.get_or_none(user=user.id, id=game_id)
    if res is None:
        raise HTTPException(status_code=404, detail="Game Result not found")
    await res.delete()


class QuizFromResultInput(BaseModel):
    title: str
    questions: list[int]


@router.post("/{game_id}/quiz")
async def create_quiz_from_result(
    game_id: UUID, data: QuizFromResultInput, user: User = Depends(get_current_user)
) -> OnlyId:
    """Creates a new quiz from some questions of a game, to repeat them."""
    res = await GameResults.objects.select_related(GameResults.quiz).get_or_none(user=user.id, id=game_id)
    if res is None:
        raise HTTPException(status_code=404, detail="Game Result not found")
    if not data.questions or not all(0 <= i < len(res.questions) for i in data.questions):
        raise HTTPException(status_code=400, detail="Questions don't exist")
    quiz = await create_copy(
        user=user,
        title=data.title,
        description=res.description,
        questions=[res.questions[i] for i in sorted(set(data.questions))],
        category=res.quiz.category,
    )
    return OnlyId(id=quiz.id)


class _SetNoteInput(BaseModel):
    note: str


@router.post("/set_note")
async def set_note(id: UUID, data: _SetNoteInput, user: User = Depends(get_current_user)) -> GameResults:
    res = await GameResults.objects.get_or_none(user=user.id, id=id)
    if res is None:
        raise HTTPException(status_code=404, detail="Game Result not found")
    res.note = data.note
    return await res.update()


@router.get("/export/{result_id}", response_class=StreamingResponse)
async def export_result(result_id: UUID, user: User = Depends(get_current_user)):
    res = await GameResults.objects.get_or_none(user=user.id, id=result_id)
    if res is None:
        raise HTTPException(status_code=404, detail="Game Result not found")
    spreadsheet = await generate_spreadsheet(
        quiz=res,
        quiz_results={str(i): answers for i, answers in enumerate(res.answers)},
        player_fields=res.custom_field_data or {},
        player_scores=res.player_scores or {},
        teams=res.teams,
    )
    filename = urllib.parse.quote(f"ClassQuiz-{res.title}-{res.timestamp.strftime('%Y-%m-%d')}.xlsx")
    return StreamingResponse(
        spreadsheet,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{filename}"},
    )
