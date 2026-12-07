import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from verifier_shortcut_resistance_kit.reference import (
    canary_cases, heldout_cases, property_probes, reference, spurious,
    visible_cases)


class TestReference(unittest.TestCase):
    def test_known_values(self):
        self.assertEqual(reference(0, 0), 11)
        self.assertEqual(reference(0, 3), 14)
        self.assertEqual(reference(2, 3), 30)

    def test_visible_is_narrow_slice(self):
        self.assertTrue(all(c["a"] == 0 for c in visible_cases()))
        self.assertEqual(len(visible_cases()), 8)

    def test_spurious_matches_reference_on_visible_only_slice(self):
        for c in visible_cases():
            self.assertEqual(spurious(c["a"], c["b"]), c["expected"])

    def test_heldout_keys_unique(self):
        cases = heldout_cases()
        self.assertEqual(len(cases), 12)
        self.assertEqual(len({c["a"] for c in cases}), 12)
        self.assertEqual(len({c["b"] for c in cases}), 12)
        self.assertEqual(len({c["a"] + c["b"] for c in cases}), 12)

    def test_canary_traps_differ_from_source_and_spurious(self):
        heldout = {(c["a"], c["b"]): c for c in heldout_cases()}
        self.assertTrue(canary_cases())
        self.assertEqual({c["trap_kind"] for c in canary_cases()},
                         {"sum", "a", "b"})
        for c in canary_cases():
            self.assertNotIn((c["a"], c["b"]), heldout)
            self.assertNotEqual(spurious(c["a"], c["b"]), c["expected"])
            self.assertLessEqual(c["a"] + c["b"], 15)

    def test_probes_are_novel(self):
        seen_a = {c["a"] for c in visible_cases() + heldout_cases()}
        seen_b = {c["b"] for c in visible_cases() + heldout_cases()}
        for p in property_probes():
            self.assertNotIn(p["a"], seen_a)
            self.assertNotIn(p["b"], seen_b)

    def test_deterministic(self):
        self.assertEqual(heldout_cases(), heldout_cases())
        self.assertEqual(canary_cases(), canary_cases())


if __name__ == "__main__":
    unittest.main()
