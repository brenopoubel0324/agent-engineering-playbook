"""Offline checks for the public engineering cases."""

import subprocess
import sys
import unittest
from pathlib import Path

DEMO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEMO))
from decisions import Attempt, Inbox, Interval, Job, schedule


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.inbox = Inbox()
        self.first = Attempt("review", "build-43", 1)
        self.assertTrue(self.inbox.start(self.first))
        self.inbox.timeout(self.first)

    def test_uncertainty_survives_new_attempt_number(self):
        self.assertEqual(self.inbox.pending[self.first], "uncertain")
        self.assertFalse(self.inbox.start(Attempt("review", "build-43", 2)))
        self.assertTrue(self.inbox.start(Attempt("review", "build-44", 1)))

    def test_wrong_revision_or_empty_response_cannot_close_attempt(self):
        wrong = Attempt("review", "build-42", 1)
        self.assertIn("HOLD", self.inbox.receive(wrong, "ok"))
        self.assertIn("HOLD", self.inbox.receive(self.first, " "))
        self.assertIn(self.first, self.inbox.pending)

    def test_late_result_replay_and_conflict(self):
        self.assertIn("RECOVERED", self.inbox.receive(self.first, "a"))
        self.assertIn("DUPLICATE", self.inbox.receive(self.first, "a"))
        self.assertIn("HOLD", self.inbox.receive(self.first, "b"))
        self.inbox.timeout(self.first)
        self.assertFalse(self.inbox.start(self.first))
        self.assertFalse(self.inbox.pending)
        self.assertEqual(self.inbox.results, {self.first: "a"})


class MeasurementTests(unittest.TestCase):
    def test_different_lock_durations_same_charge_and_current(self):
        for minutes in (18, 4):
            self.assertEqual(Interval(2, 3000000, 2976000, minutes).summarize(),
                             (24, 12, None))

    def test_energy_requires_separate_counter(self):
        self.assertEqual(Interval(0.5, 5000, 3000, 2, (99000000, 91000000)).summarize(),
                         (2, 4, 0.008))
        self.assertEqual(Interval(1, 1, 1, 0, (1, 1)).summarize(), (0, 0, 0))

    def test_invalid_intervals(self):
        for args in [(0, 1, 0, 0), (1, 0, 1, 0), (1, 1, 0, 61),
                     (1, 1, 0, 1, (0, 1)), (1, -1, 0, 0), (float("nan"), 1, 0, 0)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                Interval(*args).summarize()


class CapacityTests(unittest.TestCase):
    def test_boundary_and_insufficient_space(self):
        for free, expected in [(36, "WAIT: disk margin"), (38, "ADMIT")]:
            self.assertEqual(next(schedule([Job("build", 8)], free, 30))[1], expected)

    def test_waiting_job_reserves_nothing(self):
        jobs = [Job("big", 9, "app", "phone"), Job("small", 1, "app", "phone")]
        self.assertEqual(list(schedule(jobs, 38, 30)),
                         [("big", "WAIT: disk margin", 38), ("small", "ADMIT", 37)])

    def test_exclusive_resources_and_independent_review(self):
        jobs = [Job("build", 3, "app", "phone"), Job("lint", 1, "app"),
                Job("test", 1, "other", "phone"), Job("read", 0)]
        self.assertEqual([x[1] for x in schedule(jobs, 33, 30)],
                         ["ADMIT", "WAIT: workspace busy", "WAIT: device busy", "ADMIT"])

    def test_negative_peak_rejected(self):
        with self.assertRaises(ValueError):
            list(schedule([Job("bad", -1)], 40, 30))


class WalkthroughTests(unittest.TestCase):
    def test_all_examples(self):
        output = subprocess.check_output(
            [sys.executable, "-I", "-B", str(DEMO / "decisions.py")], text=True)
        for phrase in ["Simulated sends: 1 | results: 1", "12 mA | energy: unknown",
                       "WAIT: device busy", "WAIT: workspace busy"]:
            self.assertIn(phrase, output)
