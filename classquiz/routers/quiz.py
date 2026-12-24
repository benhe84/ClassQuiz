# SPDX-FileCopyrightText: 2023 Marlon W (Mawoka)
#
# SPDX-License-Identifier: MPL-2.0


import json
import random
import re
import uuid
from datetime import datetime
from random import randint
from typing import Literal

import ormar.exceptions

from classquiz.helpers import generate_spreadsheet, get_meili_data, handle_import_from_excel
from classquiz.helpers.access import Access, get_access, get_quiz
from classquiz.helpers.copy_quiz import create_copy
from classquiz.helpers.sources import QuizSource, get_sources
from classquiz.socket_server.teams import MAX_TEAMS, get_teams
from classquiz.helpers.category import clean_category, get_categories
from fastapi import APIRouter, Depends, HTTPException, Query, Response, UploadFile, File
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

from classquiz.auth import get_current_user, get_current_user_optional
from classquiz.db import database
from classquiz.config import redis, settings, storage, meilisearch
from classquiz.db.models import OnlyId, Quiz, User, PlayGame, GameInLobby, QuizQuestion, QuizQuestionType
from classquiz.helpers.box_controller import generate_code
from classquiz.kahoot_importer.import_quiz import import_quiz
import urllib.parse

settings = settings()

router = APIRouter()


@router.get("/get/{quiz_id}")
async def get_quiz_from_id(quiz_id: str, user: User | None = Depends(get_current_user_optional)):
    try:
        quiz_id = uuid.UUID(quiz_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="badly formed quiz id")
    quiz = await get_quiz(quiz_id, user)
    if quiz is None:
        return JSONResponse(status_code=404, content={"detail": "quiz not found"})
    return quiz


class PublicQuizResponseUser(BaseModel):
    username: str
    id: uuid.UUID


class PublicQuizResponse(Quiz.get_pydantic(exclude={"questions"})):
    user_id: PublicQuizResponseUser
    questions: list[QuizQuestion]
    likes: int
    dislikes: int
    views: int
    plays: int


@router.get("/get/public/{quiz_id}")
async def get_public_quiz(quiz_id: uuid.UUID, user: User | None = Depends(get_current_user_optional)):
    quiz = await Quiz.objects.select_related("user_id").get_or_none(id=quiz_id)
    # private quizzes are only visible to their owner and to those they are shared with
    if quiz is None or not await get_access(quiz, user.id if user else None):
        return JSONResponse(status_code=404, content={"detail": "quiz not found"})
    else:
        quiz.views += 1
        await quiz.update()
        return PublicQuizResponse(**quiz.model_dump())


@router.post("/start/{quiz_id}")
async def start_quiz(
    quiz_id: str,
    game_mode: str,
    captcha_enabled: bool = True,
    custom_field: str | None = None,
    cqcs_enabled: bool = False,
    randomize_answers: bool = False,
    teams: int = Query(0, ge=0, le=MAX_TEAMS),
    user: User = Depends(get_current_user),
):
    try:
        quiz_id = uuid.UUID(quiz_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="badly formed quiz id")
    quiz = await get_quiz(quiz_id, user)
    if quiz is None:
        return JSONResponse(status_code=404, content={"detail": "quiz not found"})
    quiz.plays += 1
    await quiz.update()
    game_pin = randint(100000, 999999)
    if custom_field == "":
        custom_field = None
    game = await redis.get(f"game:{game_pin}")
    while game is not None:
        game_pin = randint(100000, 999999)
        game = await redis.get(f"game:{game_pin}")

    if randomize_answers:
        for question in quiz.questions:
            if question["type"] == QuizQuestionType.RANGE:
                continue
            if question["type"] in (QuizQuestionType.SLIDE, QuizQuestionType.GAP):
                continue
            random.shuffle(question["answers"])

    game = PlayGame(
        quiz_id=quiz_id,
        game_pin=str(game_pin),
        questions=quiz.questions,
        game_id=uuid.uuid4(),
        title=quiz.title,
        description=quiz.description,
        captcha_enabled=captcha_enabled,
        cover_image=quiz.cover_image,
        game_mode=game_mode,
        user_id=user.id,
        background_color=quiz.background_color,
        custom_field=custom_field,
        background_image=quiz.background_image,
        teams=teams if teams > 1 else 0,
    )
    code = None
    if cqcs_enabled:
        code = generate_code(6)
        await redis.set(f"game:cqc:code:{code}", game_pin, ex=3600)
    await redis.set(f"game:{str(game.game_pin)}", game.model_dump_json(), ex=18000)
    await redis.set(f"game_pin:{user.id}:{quiz_id}", game_pin, ex=18000)

    await redis.set(
        f"game_in_lobby:{user.id.hex}",
        GameInLobby(game_id=game.game_id, game_pin=str(game_pin), quiz_title=quiz.title).model_dump_json(),
        ex=900,
    )
    return {**quiz.model_dump(exclude={"id"}), **game.model_dump(exclude={"questions"}), "cqc_code": code}


class CheckIfCaptchaEnabledResponse(BaseModel):
    enabled: bool
    game_mode: str | None = None
    custom_field: str | None = None


@router.get("/play/check_captcha/{game_pin}", response_model=CheckIfCaptchaEnabledResponse)
async def check_if_captcha_enabled(game_pin: str):
    game = await redis.get(f"game:{game_pin}")
    if game is None:
        return JSONResponse(status_code=404, content={"detail": "game not found"})
    game = PlayGame.model_validate_json(game)
    if game.captcha_enabled:
        return CheckIfCaptchaEnabledResponse(enabled=True, game_mode=game.game_mode, custom_field=game.custom_field)
    else:
        return CheckIfCaptchaEnabledResponse(enabled=False, game_mode=game.game_mode, custom_field=game.custom_field)


@router.get("/join/{game_pin}", deprecated=True)
async def get_game_id(game_pin: str):
    redis_res = await redis.get(f"game:{game_pin}")
    if redis_res is None:
        raise HTTPException(status_code=404, detail="game not found")
    else:
        return json.loads(redis_res)["game_id"]


@router.get("/list")
async def get_quiz_list(user: User = Depends(get_current_user), page_size: int | None = 10, page: int | None = 1):
    try:
        return (
            await Quiz.objects.order_by(Quiz.updated_at.desc())
            .filter(user_id=user.id)
            .paginate(page, page_size=page_size)
            .all()
        )
    except ormar.exceptions.QueryDefinitionError:
        raise HTTPException(status_code=400, detail="Invalid page(size). page(size) have to be greater than 0.")


class QuizOverviewItem(BaseModel):
    id: uuid.UUID
    title: str
    description: str | None
    public: bool
    cover_image: str | None
    created_at: datetime
    updated_at: datetime
    question_count: int
    last_played: datetime | None
    category: str | None
    plays: int
    views: int
    likes: int
    dislikes: int
    access: Literal["owner", "edit", "use"]
    owner: str
    share_count: int


@router.get("/overview")
async def get_quiz_overview(user: User = Depends(get_current_user)) -> list[QuizOverviewItem]:
    """All own and shared quizzes without their questions, so that even large collections load quickly."""
    rows = await database.fetch_all(
        """
        SELECT q.id, q.title, q.description, q.public, q.cover_image, q.created_at, q.updated_at,
               json_array_length(q.questions) AS question_count, r.last_played, q.category,
               q.plays, q.views, q.likes, q.dislikes, u.username AS owner,
               CASE WHEN q.user_id = :user_id THEN 'owner' WHEN s.can_edit THEN 'edit' ELSE 'use' END AS access,
               (SELECT count(*) FROM quiz_shares c WHERE c.quiz = q.id AND q.user_id = :user_id) AS share_count
        FROM quiz q
        JOIN users u ON u.id = q.user_id
        LEFT JOIN quiz_shares s ON s.quiz = q.id AND s."user" = :user_id
        LEFT JOIN (
            SELECT quiz, max(timestamp) AS last_played FROM game_results WHERE "user" = :user_id GROUP BY quiz
        ) r ON r.quiz = q.id
        WHERE q.user_id = :user_id OR s.id IS NOT NULL
        ORDER BY q.updated_at DESC
        """,
        {"user_id": user.id.hex},
    )
    return [QuizOverviewItem(**dict(row._mapping)) for row in rows]


class Category(BaseModel):
    name: str
    count: int


class CategoriesResponse(BaseModel):
    public: list[Category]
    own: list[Category]


@router.get("/categories")
async def list_categories(user: User | None = Depends(get_current_user_optional)) -> CategoriesResponse:
    return CategoriesResponse(public=await get_categories(), own=[] if user is None else await get_categories(user.id))


class CategoryInput(BaseModel):
    category: str | None = None


@router.patch("/category/{quiz_id}")
async def set_category(quiz_id: uuid.UUID, data: CategoryInput, user: User = Depends(get_current_user)):
    quiz = await get_quiz(quiz_id, user, Access.EDIT)
    if quiz is None:
        raise HTTPException(status_code=404, detail="quiz not found")
    category = await clean_category(data.category, user.id)
    await quiz.update(category=category)
    if quiz.public:
        meilisearch.index(settings.meilisearch_index).add_documents([await get_meili_data(quiz)])
    return {"category": category}


@router.get("/sources/{quiz_id}")
async def list_sources(quiz_id: uuid.UUID, user: User | None = Depends(get_current_user_optional)) -> list[QuizSource]:
    quiz = await get_quiz(quiz_id, user)
    if quiz is None:
        raise HTTPException(status_code=404, detail="quiz not found")
    return await get_sources(quiz)


class DuplicateInput(BaseModel):
    title: str


@router.post("/duplicate/{quiz_id}")
async def duplicate_quiz(quiz_id: uuid.UUID, data: DuplicateInput, user: User = Depends(get_current_user)) -> OnlyId:
    quiz = await get_quiz(quiz_id, user)
    if quiz is None:
        raise HTTPException(status_code=404, detail="quiz not found")
    copy = await create_copy(
        user=user,
        title=data.title,
        description=quiz.description,
        questions=quiz.questions,
        cover_image=quiz.cover_image,
        background_image=quiz.background_image,
        background_color=quiz.background_color,
        category=quiz.category,
    )
    return OnlyId(id=copy.id)


@router.post("/import/{quiz_id}")
async def import_quiz_route(quiz_id: str, response: Response, user: User = Depends(get_current_user)):
    try:
        kahoot_id = uuid.UUID(quiz_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="badly formed quiz id")
    if user.storage_used > settings.free_storage_limit:
        raise HTTPException(status_code=409, detail="Storage limit reached")
    quiz, skipped = await import_quiz(kahoot_id, user)
    response.headers["X-Skipped-Questions"] = str(skipped)
    return quiz


@router.delete("/delete/{quiz_id}")
async def delete_quiz(quiz_id: str, user: User = Depends(get_current_user)):
    try:
        quiz_id = uuid.UUID(quiz_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="badly formed quiz id")
    quiz = await Quiz.objects.get_or_none(id=quiz_id, user_id=user.id)

    if quiz is None:
        return JSONResponse(status_code=404, content={"detail": "quiz not found"})
    pics_to_delete = []
    pic_name_regex = re.compile("^.*/(.{36}--.{36})$")
    for question in quiz.questions:
        try:
            if question["image"] is not None and not str(question["image"]).startswith("https://i.imgur.com/"):
                old_image_to_delete = pic_name_regex.match(question["image"])
                if old_image_to_delete is not None:
                    pics_to_delete.append(old_image_to_delete.group(1))
        except KeyError:
            pass
    if len(pics_to_delete) != 0:
        await storage.delete(pics_to_delete)
    meilisearch.index(settings.meilisearch_index).delete_document(str(quiz.id))
    return await quiz.delete()


@router.get("/export_data/{export_token}", response_class=StreamingResponse)
async def export_quiz_answers(export_token: str, game_pin: str):
    data = await redis.get(f"export_token:{export_token}")
    if data is None:
        raise HTTPException(status_code=404, detail="export token not found")
    data = json.loads(data)
    data2 = await redis.get(f"game:{game_pin}")
    game_data = PlayGame.model_validate_json(data2)
    quiz = await Quiz.objects.get_or_none(id=game_data.quiz_id)
    if quiz is None:
        raise HTTPException(status_code=404, detail="quiz not found")

    player_fields = await redis.hgetall(f"game:{game_pin}:players:custom_fields")
    score_data = await redis.hgetall(f"game_session:{game_pin}:player_scores")
    spreadsheet = await generate_spreadsheet(
        quiz=quiz,
        quiz_results=data,
        player_fields=player_fields,
        player_scores=score_data,
        teams=await get_teams(game_data),
    )

    def iter_file():
        yield from spreadsheet

    await redis.delete(f"export_token:{export_token}")
    return StreamingResponse(
        iter_file(),
        media_type="application/vnd.ms-excel",
        headers={
            "Content-Disposition": f"attachment;filename=ClassQuiz-{urllib.parse.quote(quiz.title)}-{datetime.now().strftime('%m-%d-%Y')}.xlsx"  # noqa: E501
        },
    )


@router.post("/excel-import")
async def import_from_excel(file: UploadFile = File(), user: User = Depends(get_current_user)) -> Quiz:
    quiz = await handle_import_from_excel(file.file, user)
    return Quiz.model_validate(quiz.model_dump(exclude={"user_id": ...}))
