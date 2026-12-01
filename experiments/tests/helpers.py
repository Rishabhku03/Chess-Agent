from __future__ import annotations

import chess

from chess_tournament_api import Observation


def observation_for(
    board: chess.Board,
    *,
    remaining: float = 30.0,
    increment: float = 0.3,
    color: str | None = None,
    history: tuple[str, ...] | None = None,
    seed: int = 1,
) -> Observation:
    return Observation(
        fen=board.fen(),
        move_history=tuple(
            history if history is not None else (move.uci() for move in board.move_stack)
        ),
        my_remaining_time=remaining,
        opponent_remaining_time=remaining,
        increment=increment,
        color=color or ("white" if board.turn == chess.WHITE else "black"),
        opponent_id="opponent-a",
        match_game_index=1,
        seed=seed,
    )


def legal_ucis(board: chess.Board) -> set[str]:
    return {move.uci() for move in board.legal_moves}
