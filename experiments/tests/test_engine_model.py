from __future__ import annotations

import unittest

import chess

from chess_tournament_api import GameResult

from experiments.engine_core import DEFAULT_CONFIG, Engine
from experiments.tests.helpers import legal_ucis, observation_for


class TestOpponentModelAndPortfolio(unittest.TestCase):
    def engine(self, **overrides):
        config = dict(DEFAULT_CONFIG)
        config.update(
            {
                "time_budget": 0.4,
                "max_depth": 2,
                "time_fraction": 0.0,
                "seed_tiebreak": False,
            }
        )
        config.update(overrides)
        return Engine(config)

    def test_observation_history_updates_matchup_summary(self):
        engine = self.engine(opponent_model="bayes")
        board = chess.Board()
        history = ("e2e4", "e7e5", "g1f3", "b8c6")
        for text in history:
            board.push_uci(text)
        engine.choose_move(observation_for(board, history=history))
        summary = engine.matchup_summary()
        self.assertGreater(summary["opponent_observations"], 0)
        self.assertEqual(set(summary["opponent_counts"]), {"capture", "check", "quiet"})

    def test_bayes_allowance_zero_keeps_baseline_move(self):
        board = chess.Board(
            "r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/2N2N2/PPPP1PPP/R1BQK2R w KQkq - 0 1"
        )
        baseline = self.engine().choose_move(observation_for(board, seed=5))
        modeled = self.engine(
            opponent_model="bayes", model_allowance=0, model_candidates=1
        ).choose_move(observation_for(board, seed=5))
        self.assertEqual(modeled, baseline)

    def test_regret_probe_and_robust_return_legal_moves(self):
        board = chess.Board("8/5pk1/6p1/8/3K4/5P2/6P1/8 w - - 0 1")
        for model in ("regret", "probe", "robust"):
            with self.subTest(model=model):
                move = self.engine(
                    opponent_model=model, model_allowance=30
                ).choose_move(observation_for(board))
                self.assertIn(move, legal_ucis(board))

    def test_portfolio_selection_is_seeded_and_bounded(self):
        policies = [{"max_depth": 1}, {"max_depth": 3}]
        engine = self.engine(portfolio=policies, selection_mode="uniform")
        for seed in (11, 12, 13):
            engine.initialize(
                color="white",
                opponent_id="opp-a",
                time_control=(30.0, 0.3),
                seed=seed,
            )
            chosen = engine.matchup_summary()["active_policy"]
            self.assertIn(chosen, (0, 1))
            engine.initialize(
                color="white",
                opponent_id="opp-a",
                time_control=(30.0, 0.3),
                seed=seed,
            )
            self.assertEqual(chosen, engine.matchup_summary()["active_policy"])

    def test_portfolio_updates_are_bounded(self):
        policies = [{"max_depth": 1}, {"max_depth": 2}]
        for mode in ("exp3", "thompson", "fictitious"):
            with self.subTest(mode=mode):
                engine = self.engine(portfolio=policies, selection_mode=mode)
                engine.initialize(
                    color="white",
                    opponent_id="opp-a",
                    time_control=(30.0, 0.3),
                    seed=3,
                )
                result = GameResult(
                    game_id="g",
                    opponent_id="opp-a",
                    my_color="white",
                    outcome="win",
                    my_score=1.0,
                    opponent_score=0.0,
                    termination_code="checkmate",
                    fault_side=None,
                    moves=(),
                    my_remaining_time=20.0,
                    opponent_remaining_time=20.0,
                    starting_fen=chess.STARTING_FEN,
                    seed=3,
                    match_game_index=1,
                )
                engine.on_game_end(result)
                state = engine.portfolio_state()
                self.assertEqual(len(state["weights"]), 2)
                self.assertTrue(
                    all(0.0 <= float(value) <= 1e6 for value in state["weights"])
                )

    def test_td_weight_is_bounded_and_directionally_correct(self):
        engine = self.engine(td_adapt=True, td_rate=0.5)
        engine.initialize(
            color="white", opponent_id="opp-a", time_control=(30.0, 0.3), seed=3
        )
        start = engine.matchup_summary()["td_weight"]
        win = GameResult(
            game_id="g",
            opponent_id="opp-a",
            my_color="white",
            outcome="win",
            my_score=1.0,
            opponent_score=0.0,
            termination_code="checkmate",
            fault_side=None,
            moves=(),
            my_remaining_time=20.0,
            opponent_remaining_time=20.0,
            starting_fen=chess.STARTING_FEN,
            seed=3,
            match_game_index=1,
        )
        engine.on_game_end(win)
        after_win = engine.matchup_summary()["td_weight"]
        self.assertGreater(after_win, start)
        self.assertLessEqual(abs(after_win), 0.25)


if __name__ == "__main__":
    unittest.main()
