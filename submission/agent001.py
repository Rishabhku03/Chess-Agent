"""Catalogue: B20 — Iterative deepening anytime search. Generated file; hand edits belong in engine_core.py or variant_catalog.py."""

from __future__ import annotations

import random
import time
from typing import Any

import chess
import chess.polyglot

from chess_tournament_api import GameResult, Observation


DEFAULT_CONFIG: dict[str, Any] = {
    "max_depth": 4,
    "time_budget": 0.9,
    "time_fraction": 0.04,
    "deadline_margin": 0.08,
    "quiescence": True,
    "quiescence_limit": 4,
    "tt_size": 20000,
    "ordering": "full",
    "pvs": False,
    "aspiration": False,
    "mtdf": False,
    "lmr": False,
    "null_move": False,
    "futility": False,
    "see": False,
    "check_extension": False,
    "eval_mode": "phase",
    "mobility": False,
    "king_safety": True,
    "pawn_structure": True,
    "endgame_progress": False,
    "draw_contempt": 0,
    "seed_tiebreak": True,
    "tie_epsilon": 0,
    "opponent_model": "none",
    "model_allowance": 0,
    "model_temperature": 1.0,
    "model_candidates": 3,
    "meta_time": False,
    "stability_bonus": 0.0,
    "portfolio": [],
    "selection_mode": "fixed",
    "td_adapt": False,
    "td_rate": 0.02,
    "search_mode": "alphabeta",
}


PIECE_VALUES: dict[int, int] = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000,
}

MATE_SCORE = 100_000


# Hand-designed piece-square tables in visual order (rank 8 first, rank 1 last).
_PAWN_PST = (
    0, 0, 0, 0, 0, 0, 0, 0,
    50, 50, 50, 50, 50, 50, 50, 50,
    10, 10, 20, 30, 30, 20, 10, 10,
    5, 5, 10, 25, 25, 10, 5, 5,
    0, 0, 0, 20, 20, 0, 0, 0,
    5, -5, -10, 0, 0, -10, -5, 5,
    5, 10, 10, -20, -20, 10, 10, 5,
    0, 0, 0, 0, 0, 0, 0, 0,
)
_KNIGHT_PST = (
    -50, -40, -30, -30, -30, -30, -40, -50,
    -40, -20, 0, 0, 0, 0, -20, -40,
    -30, 0, 10, 15, 15, 10, 0, -30,
    -30, 5, 15, 20, 20, 15, 5, -30,
    -30, 0, 15, 20, 20, 15, 0, -30,
    -30, 5, 10, 15, 15, 10, 5, -30,
    -40, -20, 0, 5, 5, 0, -20, -40,
    -50, -40, -30, -30, -30, -30, -40, -50,
)
_BISHOP_PST = (
    -20, -10, -10, -10, -10, -10, -10, -20,
    -10, 0, 0, 0, 0, 0, 0, -10,
    -10, 0, 5, 10, 10, 5, 0, -10,
    -10, 5, 5, 10, 10, 5, 5, -10,
    -10, 0, 10, 10, 10, 10, 0, -10,
    -10, 10, 10, 10, 10, 10, 10, -10,
    -10, 5, 0, 0, 0, 0, 5, -10,
    -20, -10, -10, -10, -10, -10, -10, -20,
)
_ROOK_PST = (
    0, 0, 0, 0, 0, 0, 0, 0,
    5, 10, 10, 10, 10, 10, 10, 5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    0, 0, 0, 5, 5, 0, 0, 0,
)
_QUEEN_PST = (
    -20, -10, -10, -5, -5, -10, -10, -20,
    -10, 0, 0, 0, 0, 0, 0, -10,
    -10, 0, 5, 5, 5, 5, 0, -10,
    -5, 0, 5, 5, 5, 5, 0, -5,
    0, 0, 5, 5, 5, 5, 0, -5,
    -10, 5, 5, 5, 5, 5, 0, -10,
    -10, 0, 5, 0, 0, 0, 0, -10,
    -20, -10, -10, -5, -5, -10, -10, -20,
)
_KING_MID_PST = (
    -30, -40, -40, -50, -50, -40, -40, -30,
    -30, -40, -40, -50, -50, -40, -40, -30,
    -30, -40, -40, -50, -50, -40, -40, -30,
    -30, -40, -40, -50, -50, -40, -40, -30,
    -20, -30, -30, -40, -40, -30, -30, -20,
    -10, -20, -20, -20, -20, -20, -20, -10,
    20, 20, 0, 0, 0, 0, 20, 20,
    20, 30, 10, 0, 0, 10, 30, 20,
)
_KING_END_PST = (
    -50, -40, -30, -20, -20, -30, -40, -50,
    -30, -20, -10, 0, 0, -10, -20, -30,
    -30, -10, 20, 30, 30, 20, -10, -30,
    -30, -10, 30, 40, 40, 30, -10, -30,
    -30, -10, 30, 40, 40, 30, -10, -30,
    -30, -10, 20, 30, 30, 20, -10, -30,
    -30, -30, 0, 0, 0, 0, -30, -30,
    -50, -30, -30, -30, -30, -30, -30, -50,
)

_PST: dict[int, tuple[int, ...]] = {
    chess.PAWN: _PAWN_PST,
    chess.KNIGHT: _KNIGHT_PST,
    chess.BISHOP: _BISHOP_PST,
    chess.ROOK: _ROOK_PST,
    chess.QUEEN: _QUEEN_PST,
    chess.KING: _KING_MID_PST,
}


class SearchTimeout(Exception):
    """Raised inside search when the move deadline is reached."""


def build_root_board(fen: str, move_history: tuple[str, ...]) -> chess.Board:
    """Reconstruct the current position, preserving history only when proven.

    A standard-start replay is accepted only when its final FEN equals the
    supplied FEN. Otherwise the position is loaded from the FEN alone; a
    nonstandard starting position must not be treated as a standard game.
    """

    if move_history:
        board = chess.Board()
        try:
            for move_text in move_history:
                board.push_uci(move_text)
        except (ValueError, AssertionError):
            pass
        else:
            if board.fen() == fen:
                return board
    return chess.Board(fen)


def _pst_value(piece_type: int, color: bool, square: int) -> int:
    table = _PST.get(piece_type)
    if table is None:
        return 0
    rank = chess.square_rank(square)
    file_index = chess.square_file(square)
    if color == chess.WHITE:
        index = (7 - rank) * 8 + file_index
    else:
        index = rank * 8 + file_index
    return table[index]


def _phase(board: chess.Board) -> float:
    queens = len(board.pieces(chess.QUEEN, chess.WHITE)) + len(
        board.pieces(chess.QUEEN, chess.BLACK)
    )
    rooks = len(board.pieces(chess.ROOK, chess.WHITE)) + len(
        board.pieces(chess.ROOK, chess.BLACK)
    )
    minors = (
        len(board.pieces(chess.KNIGHT, chess.WHITE))
        + len(board.pieces(chess.KNIGHT, chess.BLACK))
        + len(board.pieces(chess.BISHOP, chess.WHITE))
        + len(board.pieces(chess.BISHOP, chess.BLACK))
    )
    return min(1.0, (4 * queens + 2 * rooks + minors) / 24.0)


def _king_end_value(color: bool, square: int) -> int:
    rank = chess.square_rank(square)
    file_index = chess.square_file(square)
    index = (7 - rank) * 8 + file_index if color == chess.WHITE else rank * 8 + file_index
    return _KING_END_PST[index]


def _pawn_structure(board: chess.Board, color: bool) -> int:
    pawns = board.pieces(chess.PAWN, color)
    score = 0
    files: dict[int, int] = {}
    for square in pawns:
        files[chess.square_file(square)] = files.get(chess.square_file(square), 0) + 1
    for file_index, count in files.items():
        if count > 1:
            score -= 15 * (count - 1)
        neighbours = files.get(file_index - 1, 0) + files.get(file_index + 1, 0)
        if neighbours == 0:
            score -= 12
        for square in pawns:
            if chess.square_file(square) != file_index:
                continue
            blocked = False
            rank = chess.square_rank(square)
            step = 1 if color == chess.WHITE else -1
            scan = rank + step
            while 0 <= scan <= 7:
                for other_file in (file_index - 1, file_index, file_index + 1):
                    if 0 <= other_file <= 7:
                        occupant = board.piece_at(chess.square(other_file, scan))
                        if (
                            occupant
                            and occupant.color != color
                            and occupant.piece_type == chess.PAWN
                        ):
                            blocked = True
                            break
                if blocked:
                    break
                scan += step
            if not blocked:
                score += 10
    return score


def _king_shield(board: chess.Board, color: bool) -> int:
    if not board.pieces(chess.QUEEN, chess.WHITE) and not board.pieces(
        chess.QUEEN, chess.BLACK
    ):
        return 0
    king = board.king(color)
    if king is None:
        return 0
    rank = chess.square_rank(king)
    file_index = chess.square_file(king)
    direction = 1 if color == chess.WHITE else -1
    score = 0
    for file_offset in (-1, 0, 1):
        for rank_offset in (direction, direction * 2):
            scan_file = file_index + file_offset
            scan_rank = rank + rank_offset
            if 0 <= scan_file <= 7 and 0 <= scan_rank <= 7:
                piece = board.piece_at(chess.square(scan_file, scan_rank))
                if piece is None:
                    score -= 4
                elif piece.color == color and piece.piece_type == chess.PAWN:
                    score += 8
    return score


def evaluate(board: chess.Board, config: dict[str, Any] | None = None) -> int:
    """Return a centipawn score from the side to move's perspective."""

    config = config or {}
    if board.is_checkmate():
        return -MATE_SCORE
    if board.is_game_over(claim_draw=True):
        return int(config.get("draw_contempt", 0))

    color = board.turn
    opponent = not color
    mode = str(config.get("eval_mode", "phase"))
    value = 0
    piece_types = (chess.PAWN, chess.KNIGHT, chess.BISHOP, chess.ROOK, chess.QUEEN)
    for piece_type in piece_types:
        for square in board.pieces(piece_type, color):
            value += PIECE_VALUES[piece_type]
            if mode != "material":
                value += _pst_value(piece_type, color, square)
        for square in board.pieces(piece_type, opponent):
            value -= PIECE_VALUES[piece_type]
            if mode != "material":
                value -= _pst_value(piece_type, opponent, square)
    if mode == "material":
        return value

    phase = _phase(board)
    for side in (color, opponent):
        square = board.king(side)
        if square is None:
            continue
        mid = _pst_value(chess.KING, side, square)
        end = _king_end_value(side, square)
        blended = int(mid * phase + end * (1.0 - phase))
        value += blended if side == color else -blended

    if mode == "positional":
        return value

    if config.get("pawn_structure", True):
        value += _pawn_structure(board, color) - _pawn_structure(board, opponent)
    if config.get("king_safety", True):
        value += _king_shield(board, color) - _king_shield(board, opponent)
    if config.get("mobility"):
        value += board.legal_moves.count() * 2
    if config.get("endgame_progress") and phase < 0.4:
        our_king = board.king(color)
        their_king = board.king(opponent)
        if our_king is not None and their_king is not None:
            distance = chess.square_distance(our_king, their_king)
            value += (14 - distance) * 3
    return value


class Engine:
    """A bounded, deterministic-by-seed chess decision engine."""

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self._base_config: dict[str, Any] = dict(DEFAULT_CONFIG)
        if config:
            self._base_config.update(config)
        self.config: dict[str, Any] = dict(self._base_config)
        self._rng = random.Random(0)
        self._seed = 0
        self._color = "white"
        self._opponent_id = "opponent"
        self._time_control = (30.0, 0.3)
        self._deadline = 0.0
        self._nodes = 0
        self._tt: dict[int, tuple[int, int, int, str | None]] = {}
        self._killers: dict[int, str] = {}
        self._history: dict[str, int] = {}
        self._root_scores: list[tuple[int, chess.Move]] = []
        self._seen_history_len = 0
        self._last: dict[str, Any] = {
            "best_move": None,
            "score": 0,
            "depth": 0,
            "nodes": 0,
            "elapsed": 0.0,
        }
        self._opponent_counts: dict[str, int] = {
            "capture": 0,
            "check": 0,
            "quiet": 0,
        }
        self._opponent_observations = 0
        self._active_policy: int | None = None
        self._active_probability = 1.0
        self._td_weight = 0.0
        self._portfolio_weights: list[float] = []
        self._portfolio_stats: list[dict[str, float]] = []
        self._ensure_portfolio()

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------
    def _ensure_portfolio(self) -> None:
        portfolio = self._base_config.get("portfolio") or []
        if not isinstance(portfolio, list):
            portfolio = []
        if len(self._portfolio_weights) != len(portfolio):
            self._portfolio_weights = [1.0] * len(portfolio)
            self._portfolio_stats = [
                {"wins": 0.0, "draws": 0.0, "losses": 0.0, "games": 0.0}
                for _ in portfolio
            ]

    def initialize(
        self,
        *,
        color: str,
        opponent_id: str,
        time_control: tuple[float, float],
        seed: int,
    ) -> None:
        self._color = color
        self._opponent_id = opponent_id
        self._time_control = time_control
        self._seed = seed
        self._rng = random.Random(seed)
        self._deadline = 0.0
        self._nodes = 0
        self._tt = {}
        self._killers = {}
        self._history = {}
        self._root_scores = []
        self._seen_history_len = 0
        self._last = {
            "best_move": None,
            "score": 0,
            "depth": 0,
            "nodes": 0,
            "elapsed": 0.0,
        }
        self.config = dict(self._base_config)
        self._ensure_portfolio()
        self._select_policy()

    def _select_policy(self) -> None:
        portfolio = self.config.get("portfolio") or []
        if not portfolio:
            self._active_policy = None
            return
        mode = str(self.config.get("selection_mode", "fixed"))
        if mode == "fixed":
            self._active_policy = None
            return
        count = len(portfolio)
        index = 0
        probability = 1.0 / count
        if mode == "uniform":
            index = self._rng.randrange(count)
        elif mode == "exp3":
            total = sum(self._portfolio_weights) or 1.0
            draw = self._rng.random() * total
            running = 0.0
            for candidate, weight in enumerate(self._portfolio_weights):
                running += weight
                if draw <= running:
                    index = candidate
                    break
            probability = max(1e-9, self._portfolio_weights[index] / total)
        elif mode == "thompson":
            best = -1.0
            for candidate, stats in enumerate(self._portfolio_stats):
                alpha = 1.0 + stats["wins"] + 0.5 * stats["draws"]
                beta = 1.0 + stats["losses"] + 0.5 * stats["draws"]
                sample = self._rng.betavariate(alpha, beta)
                if sample > best:
                    best = sample
                    index = candidate
        elif mode == "fictitious":
            best = -1.0
            for candidate, stats in enumerate(self._portfolio_stats):
                score = (stats["wins"] + 0.5 * stats["draws"] + 1.0) / (
                    stats["games"] + 2.0
                )
                if score > best:
                    best = score
                    index = candidate
        self._active_policy = index
        self._active_probability = probability
        override = portfolio[index]
        if isinstance(override, dict):
            self.config.update(override)

    def on_game_end(self, result: GameResult) -> None:
        self._last["outcome"] = result.outcome
        score = float(result.my_score)
        if self.config.get("td_adapt"):
            rate = float(self.config.get("td_rate", 0.02))
            self._td_weight = max(
                -0.25, min(0.25, self._td_weight + rate * (score - 0.5))
            )
        if self._active_policy is not None:
            index = self._active_policy
            if index < len(self._portfolio_stats):
                stats = self._portfolio_stats[index]
                stats["games"] += 1.0
                if score > 0.5:
                    stats["wins"] += 1.0
                elif score < 0.5:
                    stats["losses"] += 1.0
                else:
                    stats["draws"] += 1.0
            mode = str(self.config.get("selection_mode", "fixed"))
            if mode == "exp3" and index < len(self._portfolio_weights):
                probability = max(1e-9, self._active_probability)
                factor = 2.718281828459045 ** (
                    0.5 * score / probability
                )
                self._portfolio_weights[index] = min(
                    1e6, max(1e-9, self._portfolio_weights[index] * factor)
                )

    def last_result(self) -> dict[str, Any]:
        return dict(self._last)

    def matchup_summary(self) -> dict[str, Any]:
        return {
            "opponent_observations": self._opponent_observations,
            "opponent_counts": dict(self._opponent_counts),
            "active_policy": self._active_policy,
            "td_weight": self._td_weight,
            "portfolio_weights": list(self._portfolio_weights),
        }

    def portfolio_state(self) -> dict[str, Any]:
        return {
            "active_policy": self._active_policy,
            "weights": list(self._portfolio_weights),
            "stats": [dict(stats) for stats in self._portfolio_stats],
        }

    @property
    def tt_entries(self) -> int:
        return len(self._tt)

    # ------------------------------------------------------------------
    # Move selection
    # ------------------------------------------------------------------
    def choose_move(self, observation: Observation) -> str:
        started = time.monotonic()
        board = build_root_board(observation.fen, observation.move_history)
        self._update_opponent_model(observation, board)
        legal = sorted(board.legal_moves, key=lambda move: move.uci())
        if not legal:
            self._last = {
                "best_move": "0000",
                "score": 0,
                "depth": 0,
                "nodes": 0,
                "elapsed": time.monotonic() - started,
            }
            return "0000"

        fallback = legal[0]
        if len(legal) == 1:
            self._last = {
                "best_move": fallback.uci(),
                "score": 0,
                "depth": 0,
                "nodes": 0,
                "elapsed": time.monotonic() - started,
            }
            return fallback.uci()

        budget = min(
            float(self.config["time_budget"]),
            max(0.02, observation.my_remaining_time * float(self.config["time_fraction"])),
        )
        available = observation.my_remaining_time - float(self.config["deadline_margin"])
        if available <= 0.005:
            self._last = {
                "best_move": fallback.uci(),
                "score": 0,
                "depth": 0,
                "nodes": 0,
                "elapsed": time.monotonic() - started,
            }
            return fallback.uci()

        self._deadline = time.monotonic() + min(budget, available)
        hard_deadline = started + min(budget, available) + budget
        self._nodes = 0
        self._root_scores = []
        best_move = fallback
        best_score = -MATE_SCORE
        completed_depth = 0
        previous_score = 0
        previous_move: chess.Move | None = None

        for depth in range(1, int(self.config["max_depth"]) + 1):
            try:
                if self.config.get("mtdf") and depth >= 2:
                    score, move = self._root_mtdf(board, depth, previous_score)
                elif self.config.get("aspiration") and depth >= 2:
                    score, move = self._root_aspiration(
                        board, depth, previous_score
                    )
                else:
                    score, move = self._root_search(board, depth)
            except SearchTimeout:
                break
            if move is not None:
                best_move = move
                best_score = score
                completed_depth = depth
                previous_score = score
            if (
                self.config.get("meta_time")
                and previous_move is not None
                and move is not None
                and move != previous_move
            ):
                bonus = float(self.config.get("stability_bonus", 0.0))
                self._deadline = min(
                    hard_deadline, self._deadline + max(0.0, bonus)
                )
            previous_move = move
            if time.monotonic() >= self._deadline:
                break

        best_move = self._choose_root_tie(board, best_move, best_score)
        if self.config.get("opponent_model") != "none":
            best_move = self._model_choice(board, best_move, best_score)
        self._last = {
            "best_move": best_move.uci(),
            "score": best_score,
            "depth": completed_depth,
            "nodes": self._nodes,
            "elapsed": time.monotonic() - started,
        }
        return best_move.uci()

    def _choose_root_tie(
        self, board: chess.Board, best_move: chess.Move, best_score: int
    ) -> chess.Move:
        del best_score
        if not self.config.get("seed_tiebreak"):
            return best_move
        epsilon = int(self.config.get("tie_epsilon", 0))
        if not self._root_scores:
            return best_move
        best = max(score for score, _ in self._root_scores)
        candidates = [
            move for score, move in self._root_scores if score >= best - epsilon
        ]
        if not candidates:
            return best_move
        return self._rng.choice(candidates)

    # ------------------------------------------------------------------
    # Search drivers
    # ------------------------------------------------------------------
    def _root_aspiration(
        self, board: chess.Board, depth: int, previous_score: int
    ) -> tuple[int, chess.Move | None]:
        window = 50
        alpha = previous_score - window
        beta = previous_score + window
        for _ in range(3):
            score, move = self._root_search(board, depth, alpha, beta)
            if alpha < score < beta:
                return score, move
            window *= 4
            alpha = max(-MATE_SCORE, previous_score - window)
            beta = min(MATE_SCORE, previous_score + window)
        return self._root_search(board, depth)

    def _root_mtdf(
        self, board: chess.Board, depth: int, previous_score: int
    ) -> tuple[int, chess.Move | None]:
        lower = -MATE_SCORE
        upper = MATE_SCORE
        guess = max(lower, min(upper, previous_score))
        for _ in range(12):
            beta = guess + 1 if guess > lower else guess
            score, _move = self._root_search(board, depth, beta - 1, beta)
            if score < beta:
                upper = score
            else:
                lower = score
            if lower >= upper:
                break
            guess = max(lower, min(upper, (lower + upper) // 2))
            if time.monotonic() >= self._deadline:
                raise SearchTimeout
        return self._root_search(board, depth)

    def _check_deadline(self) -> None:
        if time.monotonic() >= self._deadline:
            raise SearchTimeout

    def _order_moves(self, board: chess.Board, moves: list[chess.Move]) -> list[chess.Move]:
        mode = str(self.config.get("ordering", "full"))
        if mode == "none":
            return sorted(moves, key=lambda move: move.uci())

        key_hash = chess.polyglot.zobrist_hash(board)
        tt_best = self._tt.get(key_hash) if int(self.config.get("tt_size", 20000)) > 0 else None
        tt_best_uci = tt_best[3] if tt_best is not None else None

        def key(move: chess.Move) -> tuple[int, int, str]:
            victim_value = 0
            if board.is_en_passant(move):
                victim_value = PIECE_VALUES[chess.PAWN]
            else:
                victim = board.piece_at(move.to_square)
                if victim is not None:
                    victim_value = PIECE_VALUES[victim.piece_type]
            attacker = board.piece_at(move.from_square)
            attacker_value = PIECE_VALUES[attacker.piece_type] if attacker else 0
            promotion = PIECE_VALUES.get(move.promotion, 0) if move.promotion else 0
            tactical = 1 if (victim_value or promotion) else 0
            if self.config.get("see") and victim_value and not promotion:
                tactical = 2 if victim_value >= attacker_value else 0
            priority = 2 if move.uci() == tt_best_uci else tactical
            return (-priority, -(victim_value * 10 - attacker_value + promotion), move.uci())

        ordered = sorted(moves, key=key)
        if mode == "mvv_lva" or not self.config.get("ordering"):
            return ordered
        return ordered

    def _root_search(
        self,
        board: chess.Board,
        depth: int,
        alpha: int = -MATE_SCORE,
        beta: int = MATE_SCORE,
    ) -> tuple[int, chess.Move | None]:
        moves = self._order_moves(board, list(board.legal_moves))
        if not moves:
            return self._evaluate(board), None
        full_window = alpha <= -MATE_SCORE and beta >= MATE_SCORE
        best_score = -MATE_SCORE
        best_move: chess.Move | None = None
        scores: list[tuple[int, chess.Move]] = []
        for move in moves:
            self._check_deadline()
            board.push(move)
            try:
                if full_window:
                    score = -self._negamax(
                        board, depth - 1, -MATE_SCORE, MATE_SCORE, 1, 0
                    )
                else:
                    score = -self._negamax(board, depth - 1, -beta, -alpha, 1, 0)
            finally:
                board.pop()
            scores.append((score, move))
            if score > best_score:
                best_score = score
                best_move = move
            if score > alpha:
                alpha = score
        self._root_scores = scores
        return best_score, best_move

    def _negamax(
        self,
        board: chess.Board,
        depth: int,
        alpha: int,
        beta: int,
        ply: int,
        extensions: int,
    ) -> int:
        self._nodes += 1
        if (self._nodes & 255) == 0:
            self._check_deadline()
        if board.is_checkmate():
            return -MATE_SCORE + ply
        if board.is_game_over(claim_draw=True):
            return int(self.config.get("draw_contempt", 0))
        if depth <= 0:
            if self.config.get("quiescence"):
                return self._quiesce(board, alpha, beta, ply, 0)
            return self._evaluate(board)

        key = chess.polyglot.zobrist_hash(board)
        tt_size = int(self.config.get("tt_size", 20000))
        cached = self._tt.get(key) if tt_size > 0 else None
        if cached is not None and cached[0] >= depth and cached[2] == 0:
            return cached[1]

        in_check = board.is_check()
        if (
            self.config.get("null_move")
            and not in_check
            and depth >= 3
            and ply > 0
            and self._has_non_pawn_material(board)
        ):
            board.push(chess.Move.null())
            try:
                score = -self._negamax(
                    board, depth - 3, -beta, -beta + 1, ply + 1, extensions
                )
            finally:
                board.pop()
            if score >= beta:
                return beta

        moves = self._order_moves(board, list(board.legal_moves))
        if not moves:
            return -MATE_SCORE + ply

        original_alpha = alpha
        best = -MATE_SCORE
        best_uci: str | None = None
        first = True
        searched = False
        for index, move in enumerate(moves):
            self._check_deadline()
            capture = board.is_capture(move)
            promotion = move.promotion is not None
            if (
                self.config.get("futility")
                and depth == 1
                and not in_check
                and not capture
                and not promotion
                and self._evaluate(board) + 150 <= alpha
            ):
                continue
            board.push(move)
            try:
                gives_check = board.is_check()
                new_depth = depth - 1
                new_extensions = extensions
                if (
                    self.config.get("check_extension")
                    and gives_check
                    and extensions < 2
                ):
                    new_depth = depth
                    new_extensions += 1
                reduced = new_depth
                if (
                    self.config.get("lmr")
                    and index >= 3
                    and new_depth >= 2
                    and not capture
                    and not promotion
                    and not gives_check
                    and not in_check
                ):
                    reduced = max(1, new_depth - 1)
                if self.config.get("pvs") and not first:
                    score = -self._negamax(
                        board,
                        reduced,
                        -alpha - 1,
                        -alpha,
                        ply + 1,
                        new_extensions,
                    )
                    if alpha < score < beta:
                        score = -self._negamax(
                            board,
                            new_depth,
                            -beta,
                            -alpha,
                            ply + 1,
                            new_extensions,
                        )
                else:
                    score = -self._negamax(
                        board,
                        reduced,
                        -beta,
                        -alpha,
                        ply + 1,
                        new_extensions,
                    )
            finally:
                board.pop()
            searched = True
            first = False
            if score > best:
                best = score
                best_uci = move.uci()
            if score > alpha:
                alpha = score
            if alpha >= beta:
                if not capture and not promotion:
                    self._killers[ply] = move.uci()
                    self._history[move.uci()] = self._history.get(move.uci(), 0) + 1
                break

        if not searched:
            return self._evaluate(board)
        if tt_size > 0:
            if len(self._tt) >= tt_size:
                self._tt.clear()
            if best <= original_alpha:
                flag = 1
            elif best >= beta:
                flag = 2
            else:
                flag = 0
            self._tt[key] = (depth, best, flag, best_uci)
        return best

    def _quiesce(
        self, board: chess.Board, alpha: int, beta: int, ply: int, qdepth: int
    ) -> int:
        self._nodes += 1
        if (self._nodes & 255) == 0:
            self._check_deadline()
        if board.is_checkmate():
            return -MATE_SCORE + ply
        if board.is_game_over(claim_draw=True):
            return int(self.config.get("draw_contempt", 0))

        in_check = board.is_check()
        if in_check:
            moves = list(board.legal_moves)
            if not moves:
                return -MATE_SCORE + ply
        else:
            stand_pat = self._evaluate(board)
            if stand_pat >= beta:
                return beta
            if stand_pat > alpha:
                alpha = stand_pat
            if qdepth >= int(self.config.get("quiescence_limit", 4)):
                return alpha
            moves = [
                move
                for move in board.legal_moves
                if board.is_capture(move) or move.promotion is not None
            ]

        ordered = self._order_moves(board, moves)
        best = alpha
        for move in ordered:
            self._check_deadline()
            board.push(move)
            try:
                score = -self._quiesce(board, -beta, -alpha, ply + 1, qdepth + 1)
            finally:
                board.pop()
            if score >= beta:
                return beta
            if score > best:
                best = score
            if score > alpha:
                alpha = score
        return best

    def _has_non_pawn_material(self, board: chess.Board) -> bool:
        color = board.turn
        for piece_type in (chess.KNIGHT, chess.BISHOP, chess.ROOK, chess.QUEEN):
            if board.pieces(piece_type, color):
                return True
        return False

    def _evaluate(self, board: chess.Board) -> int:
        value = evaluate(board, self.config)
        if self.config.get("td_adapt"):
            value += int(self._td_weight * _king_shield(board, board.turn))
        return value

    # ------------------------------------------------------------------
    # Bounded opponent model
    # ------------------------------------------------------------------
    def _update_opponent_model(
        self, observation: Observation, board: chess.Board
    ) -> None:
        if len(board.move_stack) != len(observation.move_history):
            return
        start = self._seen_history_len
        if start > len(board.move_stack):
            start = 0
        opponent = chess.BLACK if observation.color == "white" else chess.WHITE
        replay = chess.Board()
        observed = 0
        for index, move in enumerate(board.move_stack):
            if index >= start and replay.turn == opponent:
                is_capture = replay.is_capture(move)
                replay.push(move)
                is_check = replay.is_check()
                replay.pop()
                if is_capture:
                    category = "capture"
                elif is_check:
                    category = "check"
                else:
                    category = "quiet"
                self._opponent_counts[category] += 1
                observed += 1
            replay.push(move)
        self._opponent_observations += observed
        self._seen_history_len = len(board.move_stack)

    def _reply_category(self, board: chess.Board, move: chess.Move) -> str:
        if board.is_capture(move):
            return "capture"
        board.push(move)
        try:
            if board.is_check():
                return "check"
        finally:
            board.pop()
        return "quiet"

    def _model_choice(
        self, board: chess.Board, best_move: chess.Move, best_score: int
    ) -> chess.Move:
        if time.monotonic() + 0.05 >= self._deadline:
            return best_move
        model = str(self.config.get("opponent_model", "none"))
        candidates = [
            move
            for score, move in sorted(self._root_scores, key=lambda item: item[0], reverse=True)
            if score >= best_score - int(self.config.get("model_allowance", 0))
        ][: int(self.config.get("model_candidates", 3))]
        if not candidates:
            return best_move
        total = sum(self._opponent_counts.values())
        posterior = {
            category: (self._opponent_counts[category] + 1.0) / (total + 3.0)
            for category in ("capture", "check", "quiet")
        }
        evaluations: dict[chess.Move, dict[str, float]] = {}
        for candidate in candidates:
            board.push(candidate)
            try:
                category_values: dict[str, list[int]] = {
                    "capture": [],
                    "check": [],
                    "quiet": [],
                }
                for reply in board.legal_moves:
                    category = self._reply_category(board, reply)
                    board.push(reply)
                    try:
                        category_values[category].append(-self._evaluate(board))
                    finally:
                        board.pop()
                averages = {
                    category: (
                        sum(values) / len(values) if values else -MATE_SCORE
                    )
                    for category, values in category_values.items()
                }
                evaluations[candidate] = averages
            finally:
                board.pop()

        def expected(move: chess.Move) -> float:
            values = evaluations[move]
            return sum(
                posterior[category] * values[category]
                for category in posterior
            )

        def worst(move: chess.Move) -> float:
            return min(evaluations[move].values())

        def regret(move: chess.Move) -> float:
            values = evaluations[move]
            return max(
                max(evaluations[other][category] for other in evaluations)
                - values[category]
                for category in values
            )

        if model == "regret":
            choice = min(candidates, key=regret)
        elif model == "robust":
            choice = max(candidates, key=worst)
        elif model == "probe":
            choice = max(
                candidates,
                key=lambda move: expected(move)
                + 0.1
                * (
                    max(evaluations[move].values())
                    - min(evaluations[move].values())
                ),
            )
        else:
            choice = max(candidates, key=expected)
        return choice


from chess_tournament_api import ChessAgent, Observation


class ImprovedEngine(Engine):
    """Iterative deepening with an evaluated fallback and history-safe caching."""

    def __init__(self, config=None):
        super().__init__(config)
        self._observed_board = None
        self._observed_moves = ()
        self._repetitions = {}
        self._repetition_signature = 0

    def initialize(self, **kwargs):
        super().initialize(**kwargs)
        self._observed_board = None
        self._observed_moves = ()

    def _sync_board(self, observation):
        history = tuple(observation.move_history)
        board = None
        if (self._observed_board is not None
                and history[:len(self._observed_moves)] == self._observed_moves):
            trial = self._observed_board.copy(stack=True)
            try:
                for uci in history[len(self._observed_moves):]:
                    trial.push_uci(uci)
            except ValueError:
                pass
            else:
                if trial.fen() == observation.fen:
                    board = trial
        if board is None:
            board = build_root_board(observation.fen, history)
        self._observed_board = board.copy(stack=True)
        self._observed_moves = history
        return board

    @staticmethod
    def _count_token(key, count):
        import hashlib
        return int.from_bytes(hashlib.blake2b(
            key.to_bytes(8, 'little') + count.to_bytes(4, 'little'),
            digest_size=16).digest(), 'little')

    def _set_repetitions(self, board):
        replay = board.copy(stack=True)
        moves = []
        while replay.move_stack:
            moves.append(replay.pop())
        keys = [chess.polyglot.zobrist_hash(replay)]
        for move in reversed(moves):
            replay.push(move)
            if replay.halfmove_clock == 0:
                keys = []
            keys.append(chess.polyglot.zobrist_hash(replay))
        self._repetitions = {}
        for key in keys:
            self._repetitions[key] = self._repetitions.get(key, 0) + 1
        self._repetition_signature = 0
        for key, count in self._repetitions.items():
            self._repetition_signature ^= self._count_token(key, count)

    def _push(self, board, move):
        old_signature = self._repetition_signature
        board.push(move)
        key = chess.polyglot.zobrist_hash(board)
        if board.halfmove_clock == 0:
            token = (self._repetitions, old_signature, None, 0)
            self._repetitions = {key: 1}
            self._repetition_signature = self._count_token(key, 1)
        else:
            count = self._repetitions.get(key, 0)
            token = (None, old_signature, key, count)
            if count:
                self._repetition_signature ^= self._count_token(key, count)
            self._repetition_signature ^= self._count_token(key, count + 1)
            self._repetitions[key] = count + 1
        return token

    def _pop(self, board, token):
        previous, signature, key, count = token
        board.pop()
        if previous is not None:
            self._repetitions = previous
        elif count:
            self._repetitions[key] = count
        else:
            self._repetitions.pop(key, None)
        self._repetition_signature = signature

    def _cache_key(self, board):
        return (chess.polyglot.zobrist_hash(board), board.halfmove_clock,
                self._repetition_signature)

    @staticmethod
    def _store_score(score, ply):
        if score > MATE_SCORE - 1000:
            return score + ply
        if score < -MATE_SCORE + 1000:
            return score - ply
        return score

    @staticmethod
    def _load_score(score, ply):
        if score > MATE_SCORE - 1000:
            return score - ply
        if score < -MATE_SCORE + 1000:
            return score + ply
        return score

    def _ordered(self, board, moves, ply=0, preferred=None):
        cached = self._tt.get(self._cache_key(board))
        tt_move = cached[3] if cached else None
        killer = self._killers.get(ply)
        def priority(move):
            uci = move.uci()
            victim = board.piece_at(move.to_square)
            value = PIECE_VALUES[chess.PAWN] if board.is_en_passant(move) else (
                PIECE_VALUES[victim.piece_type] if victim else 0)
            attacker = board.piece_at(move.from_square)
            tactical = value * 10 - (PIECE_VALUES[attacker.piece_type] if attacker else 0)
            tactical += PIECE_VALUES.get(move.promotion, 0)
            return (-(uci == preferred), -(uci == tt_move),
                    -bool(value or move.promotion), -tactical,
                    -(uci == killer), -self._history.get(uci, 0), uci)
        return sorted(moves, key=priority)

    def _mate_safety(self, board, moves, stop):
        safe, unknown = [], []
        for index, move in enumerate(moves):
            if time.monotonic() >= stop:
                unknown.extend(moves[index:])
                break
            board.push(move)
            danger = False
            complete = True
            try:
                for reply in list(board.legal_moves):
                    if time.monotonic() >= stop:
                        complete = False
                        break
                    if not board.gives_check(reply):
                        continue
                    board.push(reply)
                    try:
                        if board.is_checkmate():
                            danger = True
                            break
                    finally:
                        board.pop()
            finally:
                board.pop()
            if complete and not danger:
                safe.append(move)
            elif not danger:
                unknown.append(move)
        return safe, unknown

    def choose_move(self, observation):
        started = time.monotonic()
        board = self._sync_board(observation)
        legal = sorted(board.legal_moves, key=lambda m: m.uci())
        if not legal:
            return '0000'
        available = observation.my_remaining_time - float(self.config['deadline_margin'])
        if len(legal) == 1 or available <= 0.005:
            return legal[0].uci()
        budget = min(float(self.config['time_budget']),
                     max(0.02, observation.my_remaining_time * float(self.config['time_fraction'])),
                     available)
        self._deadline = started + budget
        self._nodes = 0
        baseline = []
        for move in legal:
            if time.monotonic() >= self._deadline:
                break
            board.push(move)
            try:
                score = -self._evaluate(board)
            finally:
                board.pop()
            baseline.append((score, move))
        if not baseline:
            return legal[0].uci()
        ranked = [m for _, m in sorted(baseline, key=lambda x: (-x[0], x[1].uci()))]
        if baseline and max(s for s, _ in baseline) >= MATE_SCORE:
            return max(baseline, key=lambda x: x[0])[1].uci()
        safe, unknown = self._mate_safety(board, ranked,
            min(self._deadline, started + min(0.25, budget * 0.45)))
        allowed = safe or unknown or ranked
        allowed_uci = {m.uci() for m in allowed}
        scores = [(s, m) for s, m in baseline if m.uci() in allowed_uci]
        best_score = max(s for s, _ in scores)
        best_move = self._rng.choice([m for s, m in scores if s == best_score])
        self._set_repetitions(board)
        completed = 0
        self._root_allowed = allowed_uci
        for depth in range(1, int(self.config['max_depth']) + 1):
            try:
                score, move = self._root_search(board, depth, preferred=best_move.uci())
            except SearchTimeout:
                break
            best_score, best_move, completed = score, move, depth
            if abs(score) >= MATE_SCORE - 1000:
                break
        self._last = {'best_move':best_move.uci(), 'score':best_score,
                      'depth':completed, 'nodes':self._nodes,
                      'baseline_complete':len(baseline)==len(legal),
                      'safe_root_moves':len(safe),
                      'elapsed':time.monotonic()-started}
        return best_move.uci()

    def _root_search(self, board, depth, alpha=-MATE_SCORE, beta=MATE_SCORE, preferred=None):
        best, chosen = -MATE_SCORE, None
        moves = [m for m in board.legal_moves if m.uci() in self._root_allowed]
        for move in self._ordered(board, moves, preferred=preferred):
            self._check_deadline()
            token = self._push(board, move)
            try:
                score = -self._negamax(board, depth-1, -beta, -alpha, 1, 0)
            finally:
                self._pop(board, token)
            if chosen is None or score > best:
                best, chosen = score, move
            alpha = max(alpha, score)
            if alpha >= beta:
                break
        return best, chosen

    def _negamax(self, board, depth, alpha, beta, ply, extensions):
        self._check_deadline()
        self._nodes += 1
        if board.is_checkmate():
            return -MATE_SCORE + ply
        if board.is_game_over(claim_draw=True):
            return int(self.config.get('draw_contempt', 0))
        if depth <= 0:
            return self._quiesce(board, alpha, beta, ply, 0)
        key = self._cache_key(board)
        original_alpha, original_beta = alpha, beta
        cached = self._tt.get(key)
        if cached and cached[0] >= depth:
            value = self._load_score(cached[1], ply)
            if cached[2] == 0:
                return value
            if cached[2] == 1:
                beta = min(beta, value)
            else:
                alpha = max(alpha, value)
            if alpha >= beta:
                return value
        best, best_uci = -MATE_SCORE, None
        for move in self._ordered(board, list(board.legal_moves), ply):
            capture = board.is_capture(move)
            token = self._push(board, move)
            try:
                value = -self._negamax(board, depth-1, -beta, -alpha, ply+1, 0)
            finally:
                self._pop(board, token)
            if best_uci is None or value > best:
                best, best_uci = value, move.uci()
            alpha = max(alpha, value)
            if alpha >= beta:
                if not capture and not move.promotion:
                    self._killers[ply] = move.uci()
                    if len(self._history) >= 4096:
                        self._history.clear()
                    self._history[move.uci()] = self._history.get(move.uci(),0) + depth*depth
                break
        limit = int(self.config['tt_size'])
        if limit > 0:
            if len(self._tt) >= limit:
                self._tt.clear()
            flag = 1 if best <= original_alpha else (2 if best >= original_beta else 0)
            self._tt[key] = (depth, self._store_score(best,ply), flag, best_uci)
        return best

    def _quiesce(self, board, alpha, beta, ply, qdepth):
        self._check_deadline()
        self._nodes += 1
        if board.is_checkmate():
            return -MATE_SCORE + ply
        if board.is_game_over(claim_draw=True):
            return int(self.config.get('draw_contempt', 0))
        if board.is_check():
            moves = list(board.legal_moves)
        else:
            value = self._evaluate(board)
            if value >= beta:
                return value
            alpha = max(alpha, value)
            if qdepth >= int(self.config['quiescence_limit']):
                return alpha
            moves = [m for m in board.legal_moves if board.is_capture(m) or m.promotion]
        for move in self._ordered(board, moves, ply):
            token = self._push(board, move)
            try:
                value = -self._quiesce(board,-beta,-alpha,ply+1,qdepth+1)
            finally:
                self._pop(board,token)
            if value >= beta:
                return value
            alpha = max(alpha,value)
        return alpha


class GeneratedAgent(ChessAgent):
    name = "KiKu"
    CONFIG = {'aspiration': False,
 'check_extension': False,
 'deadline_margin': 0.08,
 'draw_contempt': 0,
 'endgame_progress': False,
 'eval_mode': 'phase',
 'futility': False,
 'king_safety': True,
 'lmr': False,
 'max_depth': 6,
 'meta_time': False,
 'mobility': False,
 'model_allowance': 0,
 'model_candidates': 3,
 'model_temperature': 1.0,
 'mtdf': False,
 'null_move': False,
 'opponent_model': 'none',
 'ordering': 'full',
 'pawn_structure': True,
 'portfolio': [],
 'pvs': False,
 'quiescence': True,
 'quiescence_limit': 4,
 'search_mode': 'alphabeta',
 'see': False,
 'seed_tiebreak': True,
 'selection_mode': 'fixed',
 'stability_bonus': 0.0,
 'td_adapt': False,
 'td_rate': 0.02,
 'tie_epsilon': 0,
 'time_budget': 0.9,
 'time_fraction': 0.04,
 'tt_size': 30000}

    def __init__(self) -> None:
        self._engine = ImprovedEngine(self.CONFIG)

    def initialize(self, *, color, opponent_id, time_control, seed) -> None:
        self._engine.initialize(
            color=color,
            opponent_id=opponent_id,
            time_control=time_control,
            seed=seed,
        )

    def choose_move(self, observation: Observation) -> str:
        return self._engine.choose_move(observation)

    def on_game_end(self, result) -> None:
        self._engine.on_game_end(result)
