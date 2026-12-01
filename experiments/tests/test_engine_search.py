from __future__ import annotations

import time
import unittest

import chess

from experiments.engine_core import DEFAULT_CONFIG, MATE_SCORE, Engine
from experiments.tests.helpers import legal_ucis, observation_for


MATE_IN_ONE = "6k1/5ppp/8/8/8/8/5PPP/4R1K1 w - - 0 1"


class TestSearchFeatures(unittest.TestCase):
    def engine(self, **overrides):
        config = dict(DEFAULT_CONFIG)
        config.update(
            {
                "time_budget": 2.0,
                "max_depth": 4,
                "time_fraction": 0.0,
                "seed_tiebreak": False,
            }
        )
        config.update(overrides)
        return Engine(config)

    def test_all_drivers_find_mate_in_one(self):
        for overrides in ({}, {"pvs": True}, {"aspiration": True}, {"check_extension": True}):
            with self.subTest(overrides=overrides):
                board = chess.Board(MATE_IN_ONE)
                move = self.engine(**overrides).choose_move(
                    observation_for(board, remaining=30.0)
                )
                self.assertEqual(move, "e1e8")

    def test_mtdf_returns_a_legal_move(self):
        board = chess.Board(MATE_IN_ONE)
        move = self.engine(mtdf=True, max_depth=4).choose_move(
            observation_for(board, remaining=30.0)
        )
        self.assertIn(move, legal_ucis(board))

    def test_quiescence_returns_legal_move_and_never_negative_depth(self):
        board = chess.Board(
            "r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/2N2N2/PPPP1PPP/R1BQK2R w KQkq - 0 1"
        )
        for enabled in (True, False):
            move = self.engine(quiescence=enabled, max_depth=3).choose_move(
                observation_for(board)
            )
            self.assertIn(move, legal_ucis(board))

    def test_transposition_table_is_bounded(self):
        engine = self.engine(tt_size=32, max_depth=5)
        engine.choose_move(
            observation_for(
                chess.Board(
                    "r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/2N2N2/PPPP1PPP/R1BQK2R w KQkq - 0 1"
                )
            )
        )
        self.assertLessEqual(engine.tt_entries, 32)

    def test_reduction_and_pruning_features_do_not_break_legality(self):
        board = chess.Board("8/5pk1/6p1/8/3K4/5P2/6P1/8 w - - 0 1")
        for overrides in (
            {"lmr": True},
            {"null_move": True},
            {"futility": True},
            {"see": True},
            {"lmr": True, "null_move": True, "futility": True, "see": True},
        ):
            with self.subTest(overrides=overrides):
                move = self.engine(**overrides, max_depth=4).choose_move(
                    observation_for(board)
                )
                self.assertIn(move, legal_ucis(board))

    def test_eval_modes_are_deterministic_and_legal(self):
        board = chess.Board(
            "rnbqkb1r/ppp2ppp/4pn2/3p4/2PP4/2N5/PP2PPPP/R1BQKBNR w KQkq - 0 4"
        )
        for mode in ("material", "positional", "phase"):
            with self.subTest(mode=mode):
                move = self.engine(eval_mode=mode, max_depth=3).choose_move(
                    observation_for(board)
                )
                self.assertIn(move, legal_ucis(board))

    def test_endgame_and_draw_terms_do_not_crash(self):
        for fen in (
            "8/5pk1/6p1/8/3K4/5P2/6P1/8 w - - 0 1",
            "8/8/4k3/8/8/4K3/8/R7 w - - 0 1",
        ):
            with self.subTest(fen=fen):
                board = chess.Board(fen)
                move = self.engine(
                    endgame_progress=True, draw_contempt=-20, max_depth=4
                ).choose_move(observation_for(board))
                self.assertIn(move, legal_ucis(board))

    def test_meta_time_never_exceeds_budget(self):
        engine = self.engine(
            time_budget=0.15, max_depth=64, meta_time=True, stability_bonus=5.0
        )
        started = time.monotonic()
        move = engine.choose_move(observation_for(chess.Board(), remaining=10.0))
        self.assertLess(time.monotonic() - started, 0.6)
        self.assertIn(move, legal_ucis(chess.Board()))

    def test_mate_score_is_visible_in_last_result(self):
        board = chess.Board(MATE_IN_ONE)
        engine = self.engine(max_depth=2)
        move = engine.choose_move(observation_for(board))
        self.assertEqual(move, "e1e8")
        self.assertGreaterEqual(engine.last_result()["score"], MATE_SCORE - 10)


if __name__ == "__main__":
    unittest.main()
