"""Synthetic records shared by scheduler and standings tests."""

from __future__ import annotations

import hashlib

import chess


def _result_text(white_score: float, black_score: float) -> str:
    if white_score > black_score:
        return "1-0"
    if black_score > white_score:
        return "0-1"
    if white_score == black_score == 0.0:
        return "*"
    return "1/2-1/2"


def make_game(
    white: str,
    black: str,
    white_score: float,
    black_score: float,
    game_id: str = "g0",
    *,
    termination: str = "checkmate",
    fault_agent_id: str | None = None,
    move_callbacks: list[dict] | None = None,
    seed: int = 1,
    match_game_index: int = 1,
) -> dict:
    if move_callbacks is None:
        move_callbacks = [
            {"agent_id": white, "color": "white", "ply": 1, "elapsed_seconds": 0.1},
            {"agent_id": black, "color": "black", "ply": 2, "elapsed_seconds": 0.1},
        ]
    return {
        "result": {
            "game_id": game_id,
            "match_id": "synthetic",
            "white_id": white,
            "black_id": black,
            "white_alias": white,
            "black_alias": black,
            "result": _result_text(white_score, black_score),
            "white_score": white_score,
            "black_score": black_score,
            "termination_code": termination,
            "fault_agent_id": fault_agent_id,
            "moves": [],
            "white_time": 20.0,
            "black_time": 20.0,
            "starting_fen": chess.STARTING_FEN,
            "seed": seed,
            "match_game_index": match_game_index,
        },
        "move_callbacks": move_callbacks,
        "initialization_faults": [],
        "hook_faults": [],
    }


make_record = make_game


def make_league_records(names: list[str], rounds: int, seed: int = 1) -> list[dict]:
    if len(names) < 2:
        return []
    players = list(names)
    if len(players) % 2:
        players.append("")
    count = len(players)
    records: list[dict] = []
    index = 0
    for round_index in range(rounds):
        for i in range(count // 2):
            a = players[i]
            b = players[count - 1 - i]
            if not a or not b:
                continue
            for game_index in (1, 2):
                digest = hashlib.sha256(
                    f"{a}:{b}:{round_index}:{game_index}:{seed}".encode("utf-8")
                ).digest()
                choice = digest[0] % 3
                if choice == 0:
                    white_score, black_score = 1.0, 0.0
                elif choice == 1:
                    white_score, black_score = 0.0, 1.0
                else:
                    white_score, black_score = 0.5, 0.5
                white, black = (a, b) if game_index == 1 else (b, a)
                if game_index == 2:
                    white_score, black_score = black_score, white_score
                records.append(
                    make_game(
                        white,
                        black,
                        white_score,
                        black_score,
                        game_id=f"g{index}",
                        seed=seed + round_index,
                        match_game_index=game_index,
                    )
                )
                index += 1
        players = [players[0]] + [players[-1]] + players[1:-1]
    return records
