from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from experiments.analyze import (
    compute_standings,
    faults_in_records,
    head_to_head,
    release_gate,
    write_experiment_report,
)
from experiments.tests.fixtures import make_record
from experiments.variant_catalog import EXCLUDED, coverage_rows, write_coverage


class TestAnalysis(unittest.TestCase):
    def test_points_percentage_and_rank_order(self):
        records = [
            make_record("A", "B", 1.0, 0.0, "g1"),
            make_record("A", "C", 0.5, 0.5, "g2"),
            make_record("B", "C", 1.0, 0.0, "g3"),
        ]
        standings = compute_standings(records)
        by_name = {row["variant"]: row for row in standings}
        self.assertAlmostEqual(by_name["A"]["points_percentage"], 1.5 / 2)
        self.assertAlmostEqual(by_name["B"]["points_percentage"], 1.0 / 2)
        self.assertEqual(standings[0]["variant"], "A")

    def test_head_to_head_breaks_equal_points(self):
        records = [
            make_record("A", "B", 1.0, 0.0, "g1"),
            make_record("B", "A", 0.0, 1.0, "g2"),
            make_record("A", "C", 0.0, 1.0, "g3"),
            make_record("C", "A", 1.0, 0.0, "g4"),
            make_record("A", "D", 0.5, 0.5, "g5"),
            make_record("D", "A", 0.5, 0.5, "g6"),
            make_record("B", "C", 1.0, 0.0, "g7"),
            make_record("C", "B", 1.0, 0.0, "g8"),
            make_record("B", "D", 1.0, 0.0, "g9"),
            make_record("D", "B", 0.0, 1.0, "g10"),
            make_record("C", "D", 1.0, 0.0, "g11"),
            make_record("D", "C", 0.0, 1.0, "g12"),
        ]
        standings = compute_standings(records)
        by_name = {row["variant"]: row for row in standings}
        self.assertEqual(
            by_name["A"]["points_percentage"], by_name["B"]["points_percentage"]
        )
        self.assertGreater(head_to_head(records, "A", "B"), head_to_head(records, "B", "A"))
        self.assertLess(
            [row["variant"] for row in standings].index("A"),
            [row["variant"] for row in standings].index("B"),
        )

    def test_fewer_faults_breaks_equal_points_and_head_to_head(self):
        records = [make_record("A", "B", 0.5, 0.5, "g1")]
        records[0]["result"]["fault_agent_id"] = "B"
        standings = compute_standings(records)
        self.assertEqual(standings[0]["variant"], "A")

    def test_mean_move_time_breaks_equal_points_faults_and_head_to_head(self):
        records = [make_record("A", "B", 0.5, 0.5, "g1")]
        records[0]["move_callbacks"] = [
            {"agent_id": "A", "elapsed_seconds": 0.2},
            {"agent_id": "B", "elapsed_seconds": 0.4},
        ]
        standings = compute_standings(records)
        self.assertEqual(standings[0]["variant"], "A")

    def test_seeded_draw_is_stable(self):
        records = [make_record("A", "B", 0.5, 0.5, "g1")]
        first = compute_standings(records, seed=123)
        second = compute_standings(records, seed=123)
        self.assertEqual([row["variant"] for row in first], [row["variant"] for row in second])

    def test_eliminated_variant_and_its_games_are_removed(self):
        records = [
            make_record("A", "B", 1.0, 0.0, "g1"),
            make_record("A", "C", 0.5, 0.5, "g2"),
            make_record("B", "C", 0.5, 0.5, "g3"),
        ]
        standings = compute_standings(records, eliminated={"B"})
        self.assertNotIn("B", {row["variant"] for row in standings})
        self.assertEqual(sum(row["games"] for row in standings), 2)

    def test_double_forfeit_eliminates_both_variants(self):
        records = [make_record("A", "B", 0.0, 0.0, "g1", termination="double_forfeit")]
        faults = faults_in_records(records)
        self.assertEqual(faults["A"], ["double_forfeit"])
        self.assertEqual(faults["B"], ["double_forfeit"])
        self.assertEqual(compute_standings(records, eliminated={"A", "B"}), [])

    def test_standings_json_is_reproducible(self):
        records = [make_record("A", "B", 1.0, 0.5, "g1")]
        first = compute_standings(records, seed=77)
        second = compute_standings(records, seed=77)
        self.assertEqual(first, second)

    def test_release_gate_rejects_faults_and_wrong_game_count(self):
        good = {"games_played": 20, "faults": 0}
        self.assertEqual(release_gate(good, good), [])
        self.assertTrue(release_gate({"games_played": 19, "faults": 0}, good))
        self.assertTrue(release_gate({"games_played": 20, "faults": 1}, good))

    def test_coverage_report_agrees_with_manifest(self):
        path = Path("experiments/COVERAGE.md")
        write_coverage(path)
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count("\n| B"), 42)
        self.assertEqual(text.count("\n| C"), 37)
        for entry_id in EXCLUDED:
            self.assertIn(entry_id, text)
        counts = {"implemented": 0, "approximate": 0, "excluded": 0}
        for row in coverage_rows():
            counts[row["status"]] += 1
        self.assertEqual(counts["excluded"], 9)
        self.assertEqual(counts["implemented"] + counts["approximate"], 70)

    def test_experiment_report_contains_standings_and_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            results = root / "results"
            results.mkdir()
            (results / "games.jsonl").write_text(
                json.dumps(make_record("A", "B", 1.0, 0.0, "g1")) + "\n",
                encoding="utf-8",
            )
            manifest = root / "freeze.json"
            manifest.write_text(
                json.dumps(
                    {
                        "entries": [
                            {
                                "entry_id": "B1",
                                "variant": "B1 Core",
                                "freeze_status": "included",
                                "included": True,
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            coverage = root / "COVERAGE.md"
            write_coverage(coverage)
            report = root / "report.md"
            write_experiment_report(results, manifest, coverage, report)
            text = report.read_text(encoding="utf-8")
            self.assertIn("## Standings", text)
            self.assertIn("## Limitations", text)
            self.assertIn("A", text)


if __name__ == "__main__":
    unittest.main()
