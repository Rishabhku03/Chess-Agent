from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import chess

from chess_student_app.controller import GameConfig

from experiments.analyze import compute_standings, faults_in_record
from experiments.generate_variants import generate_all
from experiments.league import (
    circle_rounds,
    load_completed,
    plan_round,
    run_league,
)
from experiments.run_pairing import play_pairing
from experiments.tests.fixtures import make_league_records
from experiments.variant_catalog import CATALOGUE


FAST_CONFIG = GameConfig(
    initial_time=2.0,
    increment=0.01,
    choose_move_cap=0.2,
    initialize_cap=0.5,
    on_game_end_cap=0.2,
    max_plies=40,
)


class TestLeague(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.generated = generate_all(Path("experiments/variants"))
        cls.tmp = tempfile.TemporaryDirectory()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_circle_even_covers_every_pair_once(self):
        rounds = circle_rounds(["A", "B", "C", "D"])
        self.assertEqual(len(rounds), 3)
        pairs = [frozenset(pair) for round_ in rounds for pair in round_]
        self.assertEqual(len(pairs), 6)
        self.assertEqual(len(set(pairs)), 6)
        for round_ in rounds:
            played = [name for pair in round_ for name in pair]
            self.assertEqual(sorted(played), ["A", "B", "C", "D"])

    def test_circle_odd_handles_one_bye_per_round(self):
        rounds = circle_rounds(["A", "B", "C"])
        self.assertEqual(len(rounds), 3)
        for round_ in rounds:
            self.assertEqual(len(round_), 1)
            names = {name for pair in round_ for name in pair}
            self.assertEqual(len(names), 2)
            self.assertEqual(len({"A", "B", "C"} - names), 1)

    def test_pairing_plays_two_color_reversed_games(self):
        a = CATALOGUE["B1"].variant_name
        records = play_pairing(
            self.generated["B1"],
            self.generated["B19"],
            seed=7,
            starting_fen=chess.STARTING_FEN,
            round_index=0,
            pairing_index=0,
            config=FAST_CONFIG,
        )
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["result"]["white_id"], a)
        self.assertEqual(records[1]["result"]["black_id"], a)
        self.assertEqual(records[0]["result"]["seed"], records[1]["result"]["seed"])

    def test_load_completed_ignores_truncated_final_line(self):
        path = Path(self.tmp.name) / "games.jsonl"
        path.write_text(
            '{"result": {"game_id": "one"}}\n{"result": {"game_id": "two"',
            encoding="utf-8",
        )
        self.assertEqual(load_completed(path), {"one"})

    def test_plan_round_skips_completed_and_eliminated(self):
        completed = {"g1", "g2"}
        plan = plan_round(
            0, [("A", "B"), ("C", "D")], completed, {"C"}, 7, chess.STARTING_FEN
        )
        self.assertEqual([(pairing.variant_a, pairing.variant_b) for pairing in plan], [("A", "B")])

    def test_faults_in_record_maps_agent_to_categories(self):
        record = {
            "result": {"fault_agent_id": "A", "termination_code": "illegal_move"},
            "initialization_faults": [{"agent_id": "B", "category": "initialize_timeout"}],
            "hook_faults": [{"agent_id": "A", "category": "on_game_end_exception"}],
        }
        faults = faults_in_record(record, {"A": "A", "B": "B"})
        self.assertEqual(faults["A"], ["illegal_move", "on_game_end_exception"])
        self.assertEqual(faults["B"], ["initialize_timeout"])

    def test_elimination_removes_variant_and_its_games_from_standings(self):
        records = make_league_records(["A", "B", "C"], rounds=3)
        standings = compute_standings(records, eliminated={"B"})
        self.assertNotIn("B", {row["variant"] for row in standings})
        self.assertGreater(len(standings), 0)

    def test_equal_games_at_cutoff(self):
        records = make_league_records(["A", "B", "C", "D"], rounds=3)
        counts: dict[str, int] = {}
        for record in records:
            for variant in (
                record["result"]["white_id"],
                record["result"]["black_id"],
            ):
                counts[variant] = counts.get(variant, 0) + 1
        self.assertEqual(set(counts.values()), {6})

    def test_cutoff_rolls_to_next_day_after_evening(self):
        from datetime import datetime, timedelta, timezone

        from experiments.league import cutoff_deadline

        now = datetime(2026, 11, 22, 19, 41, tzinfo=timezone(timedelta(hours=-5)))
        deadline = cutoff_deadline("11:00", now)
        self.assertEqual(
            (deadline.year, deadline.month, deadline.day, deadline.hour),
            (2026, 11, 23, 11),
        )
        morning = datetime(2026, 11, 22, 9, 0, tzinfo=timezone(timedelta(hours=-5)))
        self.assertEqual(cutoff_deadline("11:00", morning).day, 22)

    def test_mini_league_end_to_end(self):
        results = Path(self.tmp.name) / "results"
        entries = []
        for entry_id in ("B1", "B19"):
            path = self.generated[entry_id]
            entries.append(
                {
                    "entry_id": entry_id,
                    "variant": CATALOGUE[entry_id].variant_name,
                    "path": str(path),
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "included": True,
                }
            )
        manifest = Path(self.tmp.name) / "freeze.json"
        manifest.write_text(
            json.dumps({"entries": entries}, indent=2), encoding="utf-8"
        )
        status = run_league(
            manifest,
            results,
            workers=2,
            max_rounds=1,
            resume=False,
            config=FAST_CONFIG,
        )
        self.assertEqual(status["games_completed"], 2)
        self.assertEqual(status["rounds_completed"], 1)
        self.assertEqual(len((results / "games.jsonl").read_text(encoding="utf-8").splitlines()), 2)
        self.assertEqual(len(list((results / "pgn").glob("*.pgn"))), 2)
        standings = json.loads((results / "standings.json").read_text(encoding="utf-8"))
        self.assertEqual(len(standings["standings"]), 2)


if __name__ == "__main__":
    unittest.main()
