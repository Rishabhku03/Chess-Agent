from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

from chess_student_app.agent_process import AgentProcess
from chess_student_app.validation import static_checks

from experiments.analyze import package_winner


class TestPackaging(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.target = Path(self.tmp.name) / "agent001.py"

    def tearDown(self):
        self.tmp.cleanup()

    def test_package_winner_regenerates_with_kiku_and_is_submission_ready(self):
        result = package_winner(Path("experiments/variants/B1.py"), self.target)
        self.assertEqual(Path(result["path"]).name, "agent001.py")
        text = self.target.read_text(encoding="utf-8")
        self.assertIn('name = "KiKu"', text)
        self.assertNotIn('name = "B1', text)
        checks = static_checks(self.target)
        self.assertTrue(all(item["passed"] for item in checks))

    def test_packaged_file_has_exactly_one_eligible_subclass(self):
        package_winner(Path("experiments/variants/B1.py"), self.target)
        process = AgentProcess(self.target, startup_timeout=5.0)
        try:
            self.assertEqual(process.alias, "KiKu")
            self.assertEqual(process.class_name, "GeneratedAgent")
        finally:
            process.close()

    def test_package_hash_is_the_file_hash(self):
        result = package_winner(Path("experiments/variants/B1.py"), self.target)
        self.assertEqual(
            result["sha256"], hashlib.sha256(self.target.read_bytes()).hexdigest()
        )
        self.assertEqual(result["bytes"], self.target.stat().st_size)
        self.assertLessEqual(result["bytes"], 1_048_576)


if __name__ == "__main__":
    unittest.main()
