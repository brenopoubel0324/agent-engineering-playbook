"""Black-box examples and boundary checks. Run from demo/ with unittest."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

DEMO = Path(__file__).resolve().parents[1]
EXAMPLES = DEMO / "examples"
SCRIPT = DEMO / "skills" / "check-handoff" / "scripts"
sys.path.insert(0, str(SCRIPT))
import check


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.scope = check.read_json(EXAMPLES / "accepted.json")
        self.report = check.read_json(EXAMPLES / "review-43.json")
        self.items = self.report["observations"]
        self.digest = self.items["restore"]["sha256"]

    def statuses(self):
        return {
            name: state
            for name, state, _ in check.review(self.scope, self.report, self.digest)
        }

    def cli(self, revision, artifact):
        return subprocess.run(
            [
                sys.executable,
                str(SCRIPT / "check.py"),
                str(EXAMPLES / "accepted.json"),
                str(EXAMPLES / f"review-{revision}.json"),
                str(EXAMPLES / artifact),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    def test_old_result_does_not_cover_new_bytes(self):
        result = self.cli(42, "build-42.txt")
        self.assertEqual(result.returncode, 1)
        self.assertIn("STALE", result.stdout)
        self.assertIn("PASS", result.stdout)
        self.assertEqual(result.stdout.splitlines()[-1], "HOLD")

    def test_complete_report(self):
        result = self.cli(43, "build-43.txt")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.splitlines()[-1], "COVERED")

    def test_swapped_artifact(self):
        result = self.cli(43, "build-42.txt")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.count("STALE"), 2)

    def test_unreadable_artifact(self):
        result = self.cli(43, "missing.txt")
        self.assertEqual(result.returncode, 2)
        self.assertIn("INVALID", result.stderr)

    def test_candidate_cannot_shrink_scope(self):
        del self.items["offline"]
        self.assertEqual(self.statuses(), {"restore": "PASS", "offline": "MISSING"})

    def test_explicit_failure(self):
        self.items["restore"].update(result="fail", note="Saved routes disappeared.")
        self.assertEqual(self.statuses()["restore"], "FAIL")

    def test_changed_cut(self):
        self.report["cut"] = "another-scope"
        self.assertEqual(self.statuses(), {"cut": "MISMATCH"})

    def test_empty_scope(self):
        self.scope["checks"] = {}
        self.items.clear()
        with self.assertRaises(ValueError):
            self.statuses()

    def test_bad_record(self):
        for key, value in (("sha256", "abc"), ("result", True), ("note", " ")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.items["offline"] = dict(self.items["restore"], **{key: value})
                self.statuses()

    def test_ambiguous_json(self):
        with self.assertRaises(ValueError):
            json.loads(
                '{"offline": "fail", "offline": "pass"}',
                object_pairs_hook=check.unique_object,
            )

    def test_unknown_check(self):
        self.items["unplanned"] = self.items["restore"]
        with self.assertRaises(ValueError):
            self.statuses()


if __name__ == "__main__":
    unittest.main()
