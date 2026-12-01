"""Play one color-reversed league pairing through the starter controller."""

from __future__ import annotations

import dataclasses
from pathlib import Path

import chess

from chess_student_app.controller import (
    GameConfig,
    WorkerEndpoint,
    play_game,
    stable_id,
)


def play_pairing(
    variant_a: Path,
    variant_b: Path,
    *,
    seed: int,
    starting_fen: str,
    round_index: int,
    pairing_index: int,
    config: GameConfig | None = None,
    skip_game_ids: set[str] | None = None,
    name_a: str | None = None,
    name_b: str | None = None,
) -> list[dict]:
    config = config or GameConfig()
    skip = skip_game_ids or set()
    endpoint_a = WorkerEndpoint(str(variant_a), startup_timeout=5.0)
    endpoint_b = WorkerEndpoint(str(variant_b), startup_timeout=5.0)
    alias_a = name_a or endpoint_a.alias
    alias_b = name_b or endpoint_b.alias
    match_id = stable_id("league", round_index, alias_a, alias_b, seed)
    records: list[dict] = []
    try:
        for game_index in (1, 2):
            game_id = stable_id(match_id, game_index, seed, starting_fen)
            if game_id in skip:
                continue
            if game_index == 1:
                white, black = endpoint_a, endpoint_b
                white_id, black_id = alias_a, alias_b
                white_opponent, black_opponent = "opponent-b", "opponent-a"
            else:
                white, black = endpoint_b, endpoint_a
                white_id, black_id = alias_b, alias_a
                white_opponent, black_opponent = "opponent-a", "opponent-b"
            record = play_game(
                white,
                black,
                white_id=white_id,
                black_id=black_id,
                white_opponent_id=white_opponent,
                black_opponent_id=black_opponent,
                match_id=match_id,
                match_game_index=game_index,
                seed=seed,
                config=config,
                starting_fen=starting_fen,
            )
            record["round_index"] = round_index
            record["pairing_index"] = pairing_index
            record["variant_a"] = alias_a
            record["variant_b"] = alias_b
            record["game_index"] = game_index
            record["game_config"] = dataclasses.asdict(config)
            records.append(record)
    finally:
        endpoint_a.close()
        endpoint_b.close()
    return records
