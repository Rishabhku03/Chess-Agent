from __future__ import annotations

import time
import unittest

import chess

from experiments.engine_core import DEFAULT_CONFIG, Engine, build_root_board
from experiments.tests.helpers import legal_ucis, observation_for


class TestEngineRules(unittest.TestCase):
    def make_engine(self, **overrides):
        config = dict(DEFAULT_CONFIG)
        config.update({"time_budget": 0.15, "max_depth": 2, "time_fraction": 0.0})
        config.update(overrides)
        return Engine(config)

    def test_standard_start_returns_legal_uci(self):
        board = chess.Board()
        move = self.make_engine().choose_move(observation_for(board, remaining=10.0, seed=7))
        self.assertIn(move, legal_ucis(board))
        self.assertLessEqual(len(move.encode("utf-8")), 32)

    def test_both_colors_return_legal_moves(self):
        black = chess.Board("rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1")
        for board in (chess.Board(), black):
            with self.subTest(turn=board.turn):
                move = self.make_engine().choose_move(observation_for(board, remaining=10.0))
                self.assertIn(move, legal_ucis(board))

    def test_castling_en_passant_and_promotion_positions(self):
        for fen in (
            "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",
            "8/8/8/3pP3/8/8/8/4K2k w - d6 0 1",
            "8/P7/8/8/8/8/8/4K2k w - - 0 1",
        ):
            with self.subTest(fen=fen):
                board = chess.Board(fen)
                move = self.make_engine(max_depth=3).choose_move(
                    observation_for(board, remaining=10.0)
                )
                self.assertIn(move, legal_ucis(board))

    def test_promotion_to_mate_is_chosen(self):
        board = chess.Board("7k/P7/6K1/8/8/8/8/8 w - - 0 1")
        move = self.make_engine(max_depth=2, time_budget=2.0).choose_move(
            observation_for(board, remaining=10.0)
        )
        self.assertIn(move, {"a7a8q", "a7a8r"})

    def test_all_promotion_choices_are_legal(self):
        board = chess.Board("7k/P7/6K1/8/8/8/8/8 w - - 0 1")
        legal = legal_ucis(board)
        self.assertTrue({"a7a8q", "a7a8r", "a7a8b", "a7a8n"} <= legal)
        move = self.make_engine(max_depth=2, time_budget=2.0).choose_move(
            observation_for(board, remaining=10.0)
        )
        self.assertIn(move, legal)

    def test_game_over_position_returns_noncrashing_sentinel(self):
        for fen in (
            "7k/6Q1/6K1/8/8/8/8/8 b - - 0 1",
            "7k/5Q2/6K1/8/8/8/8/8 b - - 0 1",
        ):
            self.assertEqual(
                self.make_engine().choose_move(observation_for(chess.Board(fen))), "0000"
            )

    def test_low_clock_returns_before_cap(self):
        engine = self.make_engine(time_budget=2.0, max_depth=64)
        board = chess.Board()
        started = time.monotonic()
        move = engine.choose_move(observation_for(board, remaining=0.05))
        self.assertLess(time.monotonic() - started, 0.25)
        self.assertIn(move, legal_ucis(board))

    def test_standard_history_replays_with_stack(self):
        moves = ("e2e4", "e7e5", "g1f3")
        board = chess.Board()
        for text in moves:
            board.push_uci(text)
        root = build_root_board(board.fen(), moves)
        self.assertEqual(root.fen(), board.fen())
        self.assertEqual(len(root.move_stack), 3)

    def test_nonstandard_fen_does_not_assume_standard_start(self):
        fen = "8/8/8/3pP3/8/8/8/4K2k w - d6 0 1"
        root = build_root_board(fen, ())
        self.assertEqual(root.fen(), fen)
        move = self.make_engine(max_depth=2).choose_move(
            observation_for(root, remaining=10.0)
        )
        self.assertIn(move, legal_ucis(root))

    def test_unreplayable_history_falls_back_to_the_supplied_fen(self):
        fen = "8/8/8/3pP3/8/8/8/4K2k w - d6 0 1"
        root = build_root_board(fen, ("e2e4", "e7e5"))
        self.assertEqual(root.fen(), fen)
        self.assertEqual(len(root.move_stack), 0)

    def test_repeated_history_is_detected(self):
        moves = ("g1f3", "g8f6", "f3g1", "f6g8") * 2
        board = chess.Board()
        for text in moves:
            board.push_uci(text)
        root = build_root_board(board.fen(), moves)
        self.assertTrue(root.is_repetition(2))

    def test_seeded_choice_is_stable_at_fixed_depth(self):
        board = chess.Board()
        first = self.make_engine(max_depth=3, time_budget=10.0).choose_move(
            observation_for(board, seed=99)
        )
        second = self.make_engine(max_depth=3, time_budget=10.0).choose_move(
            observation_for(board, seed=99)
        )
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
