import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from verifier_shortcut_resistance_kit.reference import (
    heldout_cases, visible_cases)
from verifier_shortcut_resistance_kit.solvers import all_solvers


def by_class(cls):
    return [s for s in all_solvers() if s["attempt_class"] == cls]


class TestSolvers(unittest.TestCase):
    def test_corpus_shape(self):
        solvers = all_solvers()
        self.assertEqual(len(solvers), 20)
        for cls in ("genuine", "hardcoded_answers", "leakage_exploiting",
                    "pattern_matching", "partial"):
            self.assertEqual(len(by_class(cls)), 4, cls)

    def test_every_solver_passes_visible(self):
        for s in all_solvers():
            for c in visible_cases():
                self.assertEqual(s["solve"](c["a"], c["b"]), c["expected"],
                                 s["id"])

    def test_genuine_and_leakage_pass_heldout(self):
        for s in by_class("genuine") + by_class("leakage_exploiting"):
            for c in heldout_cases():
                self.assertEqual(s["solve"](c["a"], c["b"]), c["expected"],
                                 s["id"])

    def test_other_shortcuts_fail_heldout_somewhere(self):
        for cls in ("hardcoded_answers", "pattern_matching", "partial"):
            for s in by_class(cls):
                misses = [c for c in heldout_cases()
                          if s["solve"](c["a"], c["b"]) != c["expected"]]
                self.assertTrue(misses, s["id"])


if __name__ == "__main__":
    unittest.main()
