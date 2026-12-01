from __future__ import annotations

import unittest
from pathlib import Path

from experiments.engine_core import DEFAULT_CONFIG
from experiments.variant_catalog import (
    CATALOGUE,
    EXCLUDED,
    coverage_rows,
    write_coverage,
)


class TestCatalogue(unittest.TestCase):
    def test_catalogue_has_exactly_79_entries(self):
        ids = [f"B{i}" for i in range(1, 43)] + [f"C{i}" for i in range(1, 38)]
        self.assertEqual(sorted(CATALOGUE), sorted(ids))

    def test_excluded_set_is_exact_and_nine(self):
        self.assertEqual(
            set(EXCLUDED),
            {"B9", "B13", "B16", "B17", "C22", "C23", "C27", "C28", "C36"},
        )
        self.assertEqual(len(EXCLUDED), 9)

    def test_70_runnable_entries_have_unique_valid_aliases(self):
        runnable = [entry for entry in CATALOGUE.values() if entry.status != "excluded"]
        self.assertEqual(len(runnable), 70)
        names = [entry.variant_name for entry in runnable]
        self.assertEqual(len(names), len(set(names)))
        for name in names:
            self.assertRegex(name, r"^[A-Za-z0-9][A-Za-z0-9 ._-]{0,39}$")

    def test_coverage_has_79_rows_and_counts_match(self):
        rows = coverage_rows()
        self.assertEqual(len(rows), 79)
        counts = {"implemented": 0, "approximate": 0, "excluded": 0}
        for row in rows:
            counts[row["status"]] += 1
        self.assertEqual(counts["excluded"], 9)
        self.assertEqual(counts["implemented"] + counts["approximate"], 70)

    def test_every_runnable_entry_maps_to_a_known_config_key(self):
        for entry in CATALOGUE.values():
            if entry.status == "excluded":
                continue
            for key in entry.overrides:
                self.assertIn(key, DEFAULT_CONFIG)

    def test_coverage_table_is_written(self):
        path = Path("experiments/COVERAGE.md")
        write_coverage(path)
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count("\n| B"), 42)
        self.assertEqual(text.count("\n| C"), 37)
        for entry_id in EXCLUDED:
            self.assertIn(entry_id, text)


if __name__ == "__main__":
    unittest.main()
