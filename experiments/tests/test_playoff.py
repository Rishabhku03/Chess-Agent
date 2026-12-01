from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import chess

from experiments.playoff import (
    PLAYOFF_POSITIONS,
    SERIES_LENGTHS,
    resolve_series,
    run_series,
    select_submission,
    series_tasks,
)
from experiments.tests.fixtures import make_record


class TestPlayoff(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def never_called(self, *args, **kwargs):
        raise AssertionError("the runner must not be called")

    def fake_runner(self, a_wins: int, b_wins: int, draws: int = 0):
        def runner(path_a, path_b, *, seed, starting_fen, round_index, pairing_index,
                   config=None, skip_game_ids=None, name_a=None, name_b=None):
            del path_a, path_b, starting_fen, round_index, pairing_index, config, skip_game_ids
            a = name_a or "A"
            b = name_b or "B"
            records = []
            index = 0
            for _ in range(a_wins):
                records.append(make_record(a, b, 1.0, 0.0, f"g{seed}-{index}"))
                index += 1
            for _ in range(b_wins):
                records.append(make_record(a, b, 0.0, 1.0, f"g{seed}-{index}"))
                index += 1
            for _ in range(draws):
                records.append(make_record(a, b, 0.5, 0.5, f"g{seed}-{index}"))
                index += 1
            return records

        return runner

    def test_positions_are_legal_and_distinct(self):
        self.assertGreaterEqual(len(PLAYOFF_POSITIONS), 8)
        fens = [item["fen"] for item in PLAYOFF_POSITIONS]
        self.assertEqual(len(fens), len(set(fens)))
        for item in PLAYOFF_POSITIONS:
            board = chess.Board(item["fen"])
            self.assertTrue(board.is_valid())
            self.assertFalse(board.is_game_over(claim_draw=True))

    def test_series_lengths(self):
        self.assertEqual(
            SERIES_LENGTHS, {"quarterfinal": 4, "semifinal": 6, "final": 8}
        )

    def test_series_tasks_are_color_reversed(self):
        tasks = series_tasks("A", "B", 4, PLAYOFF_POSITIONS, seed=9)
        self.assertEqual(len(tasks), 4)
        self.assertEqual(tasks[0]["white"], "A")
        self.assertEqual(tasks[1]["white"], "B")
        self.assertEqual(tasks[0]["position"], tasks[1]["position"])
        self.assertEqual(len({task["position"] for task in tasks}), 2)

    def test_tied_series_gets_one_extra_pair_then_higher_rank(self):
        result = resolve_series(
            "A", "B", regular_score=(2.0, 2.0), extra_score=(1.0, 1.0), higher_rank="A"
        )
        self.assertEqual(result["winner"], "A")
        self.assertTrue(result["used_extra_pair"])
        self.assertEqual(result["games"], 6)

    def test_untied_series_has_no_extra_pair(self):
        result = resolve_series(
            "A", "B", regular_score=(2.5, 1.5), extra_score=None, higher_rank="B"
        )
        self.assertEqual(result["winner"], "A")
        self.assertFalse(result["used_extra_pair"])
        self.assertEqual(result["games"], 4)

    def test_run_series_plays_two_positions_and_extra_pair(self):
        paths = {"A": Path("A.py"), "B": Path("B.py")}
        result = run_series(
            "A",
            "B",
            4,
            results_dir=Path(self.tmp.name),
            paths=paths,
            seed=10,
            higher_rank="A",
            runner=self.fake_runner(a_wins=1, b_wins=1, draws=0),
        )
        self.assertTrue(result["used_extra_pair"])
        self.assertEqual(result["winner"], "A")
        self.assertEqual(result["games"], 6)

    def test_selection_uses_league_leader_when_it_is_champion(self):
        result = select_submission(
            "A",
            "A",
            results_dir=Path(self.tmp.name),
            runner=self.never_called,
        )
        self.assertEqual(result["winner"], "A")
        self.assertEqual(result["method"], "league_leader")
        self.assertEqual(result["games"], 0)

    def test_selection_plays_eight_games_when_leaders_differ(self):
        result = select_submission(
            "A",
            "B",
            results_dir=Path(self.tmp.name),
            paths={"A": Path("A.py"), "B": Path("B.py")},
            head_to_head_games=8,
            runner=self.fake_runner(a_wins=1, b_wins=0, draws=1),
        )
        self.assertEqual(result["games"], 8)
        self.assertEqual(result["winner"], "A")
        self.assertEqual(result["method"], "head_to_head")

    def test_selection_tie_falls_back_to_league_rank(self):
        result = select_submission(
            "A",
            "B",
            results_dir=Path(self.tmp.name),
            paths={"A": Path("A.py"), "B": Path("B.py")},
            head_to_head_games=8,
            runner=self.fake_runner(a_wins=1, b_wins=1, draws=0),
        )
        self.assertEqual(result["winner"], "A")
        self.assertTrue(result["tie_fallback"])


if __name__ == "__main__":
    unittest.main()
