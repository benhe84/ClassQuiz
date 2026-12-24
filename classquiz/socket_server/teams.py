# SPDX-FileCopyrightText: 2026 benhe84
#
# SPDX-License-Identifier: MPL-2.0

import random

from classquiz.config import redis
from classquiz.db.models import GamePlayer, PlayGame

# Order of the shapes on the answers, which are also the signs of the teams
TEAM_NAMES = ["Kreis", "Dreieck", "Quadrat", "Kreuz"]
MAX_TEAMS = len(TEAM_NAMES)


def _key(game_pin: str) -> str:
    return f"game_session:{game_pin}:teams"


# Puts the player into the smallest team. In one step, because a whole class joins at the same time.
_JOIN_TEAM_SCRIPT = """
local team = redis.call('HGET', KEYS[1], ARGV[1])
if team then return tonumber(team) end
local sizes = {}
for i = 0, ARGV[2] - 1 do sizes[i] = 0 end
for _, t in ipairs(redis.call('HVALS', KEYS[1])) do
    t = tonumber(t)
    if sizes[t] then sizes[t] = sizes[t] + 1 end
end
local smallest = 0
for i = 1, ARGV[2] - 1 do
    if sizes[i] < sizes[smallest] then smallest = i end
end
redis.call('HSET', KEYS[1], ARGV[1], smallest)
redis.call('EXPIRE', KEYS[1], 18000)
return smallest
"""


async def join_team(game: PlayGame, username: str) -> int | None:
    if not game.teams:
        return None
    return int(await redis.eval(_JOIN_TEAM_SCRIPT, 1, _key(game.game_pin), username, game.teams))


async def leave_team(game_pin: str, username: str) -> None:
    await redis.hdel(_key(game_pin), username)


async def get_players(game_pin: str) -> list[GamePlayer]:
    players = await redis.smembers(f"game_session:{game_pin}:players")
    return [GamePlayer.model_validate_json(player) for player in players]


async def get_teams(game: PlayGame) -> dict[str, int]:
    """Team of every player, also of those who joined with a controller."""
    if not game.teams:
        return {}
    return {player.username: await join_team(game, player.username) for player in await get_players(game.game_pin)}


async def shuffle_teams(game: PlayGame) -> dict[str, int]:
    names = [player.username for player in await get_players(game.game_pin)]
    random.shuffle(names)
    teams = {name: i % game.teams for i, name in enumerate(names)}
    if teams:
        await redis.hset(_key(game.game_pin), mapping=teams)
    return teams


async def get_team_scores(game: PlayGame) -> list[dict]:
    """Average points per person, so that teams of different sizes have the same chances."""
    teams = await get_teams(game)
    points = await redis.hgetall(f"game_session:{game.game_pin}:player_scores")
    result = []
    for team in range(game.teams):
        members = [name for name, player_team in teams.items() if player_team == team]
        total = sum(int(points.get(name, 0)) for name in members)
        result.append({"team": team, "size": len(members), "score": round(total / len(members)) if members else 0})
    return result
