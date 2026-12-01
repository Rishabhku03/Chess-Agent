from __future__ import annotations

import time
import unittest

import chess

from chess_tournament_api import GameResult

from experiments.engine_core import DEFAULT_CONFIG, Engine
from experiments.tests.helpers import observation_for


class TestLifecycle(unittest.TestCase):
    def test_initialize_resets_per_game_state_but_keeps_matchup_memory(self):
        engine = Engine(
            dict(DEFAULT_CONFIG, opponent_model="bayes", time_budget=0.1, max_depth=1)
        )
        board = chess.Board()
        history = ("e2e4", "e7e5")
        for text in history:
            board.push_uci(text)
        engine.choose_move(observation_for(board, history=history, remaining=10.0))
        before = engine.matchup_summary()["opponent_observations"]
        self.assertGreater(before, 0)
        engine.initialize(
            color="black", opponent_id="opp-a", time_control=(30.0, 0.3), seed=2
        )
        after = engine.matchup_summary()["opponent_observations"]
        self.assertEqual(before, after)
        self.assertEqual(engine.last_result()["depth"], 0)

    def test_fresh_instance_clears_memory(self):
        self.assertEqual(Engine().matchup_summary()["opponent_observations"], 0)

    def test_on_game_end_stays_within_cap(self):
        engine = Engine()
        result = GameResult(
            game_id="g",
            opponent_id="opp-a",
            my_color="white",
            outcome="draw",
            my_score=0.5,
            opponent_score=0.5,
            termination_code="fifty_moves",
            fault_side=None,
            moves=(),
            my_remaining_time=1.0,
            opponent_remaining_time=1.0,
            starting_fen=chess.STARTING_FEN,
            seed=1,
            match_game_index=1,
        )
        started = time.monotonic()
        engine.on_game_end(result)
        self.assertLess(time.monotonic() - started, 0.5)


if __name__ == "__main__":
    unittest.main()
