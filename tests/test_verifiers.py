import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from verifier_shortcut_resistance_kit.verifiers import (
    all_designs, headline, score_components, search_combinations)


def design(did):
    return next(d for d in all_designs() if d["id"] == did)


class TestVerifiers(unittest.TestCase):
    def test_visible_catches_nothing(self):
        self.assertEqual(design("exact_visible")["shortcut_catch_rate"], 0.0)
        self.assertEqual(design("exact_visible")["genuine_pass_rate"], 1.0)

    def test_single_designs_each_miss_a_class(self):
        self.assertEqual(design("heldout_rotation")["shortcut_catch_rate"], 0.75)
        self.assertEqual(design("canary")["shortcut_catch_rate"], 0.75)
        self.assertEqual(design("property")["shortcut_catch_rate"], 0.75)

    def test_combined_catches_all(self):
        combined = design("combined")
        self.assertEqual(combined["shortcut_catch_rate"], 1.0)
        self.assertEqual(combined["genuine_pass_rate"], 1.0)
        self.assertEqual(combined["checks_per_case"], 6)

    def test_headline_is_cheapest_sufficient_combination(self):
        head = headline()
        self.assertEqual(head["components"], ["heldout_rotation", "canary"])
        self.assertEqual(head["checks_per_case"], 2)
        self.assertEqual(head["shortcut_catch_rate"], 1.0)
        self.assertEqual(head["genuine_pass_rate"], 1.0)

    def test_no_cheaper_combination_meets_thresholds(self):
        for combo in search_combinations():
            if combo["checks_per_case"] < 2:
                self.assertLess(combo["shortcut_catch_rate"], 0.90)

    def test_cost_is_sum_of_components(self):
        scored = score_components(("canary", "property"))
        self.assertEqual(scored["checks_per_case"], 4)


if __name__ == "__main__":
    unittest.main()
