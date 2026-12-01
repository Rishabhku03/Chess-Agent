from __future__ import annotations

import ast
import tempfile
import unittest
from pathlib import Path

from chess_student_app.agent_process import AgentProcess
from chess_student_app.validation import static_checks

from experiments.engine_core import DEFAULT_CONFIG
from experiments.generate_variants import (
    generate_all,
    render_variant,
    smoke_variant,
    write_freeze_manifest,
)
from experiments.variant_catalog import CATALOGUE, Entry


class TestGenerator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.out_dir = Path(cls._tmp.name)
        cls.engine_source = Path("experiments/engine_core.py").read_text(encoding="utf-8")
        cls.generated = generate_all(cls.out_dir, cls.engine_source)

    @classmethod
    def tearDownClass(cls):
        cls._tmp.cleanup()

    def test_render_variant_is_standalone_and_has_one_subclass(self):
        source = render_variant(self.engine_source, CATALOGUE["B1"])
        tree = ast.parse(source)
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module.split(".")[0])
        self.assertNotIn("experiments", imports)
        self.assertIn("chess_tournament_api", imports)
        classes = [node for node in tree.body if isinstance(node, ast.ClassDef)]
        self.assertEqual(
            len([node for node in classes if node.name == "GeneratedAgent"]), 1
        )
        self.assertIn('name = "B1', source)

    def test_generated_file_passes_static_checks_and_constructs(self):
        path = self.generated["B1"]
        result = static_checks(path)
        self.assertTrue(
            all(item["passed"] for item in result if item["name"] != "filename")
        )
        process = AgentProcess(path, startup_timeout=5.0)
        try:
            self.assertEqual(process.class_name, "GeneratedAgent")
        finally:
            process.close()

    def test_generate_all_emits_70_files_with_headers(self):
        self.assertEqual(len(self.generated), 70)
        for entry_id, path in self.generated.items():
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith('"""Catalogue: ' + entry_id))

    def test_smoke_variant_completes_one_game(self):
        entry = Entry(
            entry_id="T1",
            title="Smoke fixture",
            status="implemented",
            variant_name="T1 Smoke",
            overrides=dict(DEFAULT_CONFIG, time_budget=0.02, max_depth=1),
            note="",
        )
        path = self.out_dir / "T1.py"
        path.write_text(render_variant(self.engine_source, entry), encoding="utf-8")
        result = smoke_variant(path)
        self.assertTrue(result["static_passed"])
        self.assertTrue(result["game_completed"], result["fault"])
        self.assertIsNone(result["fault"])

    def test_freeze_manifest_marks_failed_smoke_not_implemented(self):
        manifest = write_freeze_manifest(
            self.out_dir / "freeze-test.json",
            {"B1": CATALOGUE["B1"]},
            {"B1": self.generated["B1"]},
            {
                "B1": {
                    "static_passed": True,
                    "game_completed": False,
                    "fault": "illegal_move",
                }
            },
            "2026-11-22T00:00:00-05:00",
        )
        row = manifest["entries"][0]
        self.assertFalse(row["included"])
        self.assertEqual(row["freeze_status"], "not_implemented")
        self.assertEqual(manifest["included"], 0)


if __name__ == "__main__":
    unittest.main()
