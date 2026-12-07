"""Golden evals -> evals/eval_report.json (byte-stable across runs)."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from verifier_shortcut_resistance_kit.report import build_report  # noqa: E402
from verifier_shortcut_resistance_kit.verifiers import all_designs  # noqa: E402


def golden_checks(report):
    designs = {d["id"]: d for d in all_designs()}
    return [
        {"name": "visible_design_catches_no_shortcuts",
         "passed": designs["exact_visible"]["shortcut_catch_rate"] == 0.0},
        {"name": "heldout_misses_leakage",
         "passed": designs["heldout_rotation"]["per_class"]
         ["leakage_exploiting"]["passed"] == 4},
        {"name": "canary_catches_leakage",
         "passed": designs["canary"]["per_class"]
         ["leakage_exploiting"]["passed"] == 0},
        {"name": "canary_misses_partial",
         "passed": designs["canary"]["per_class"]["partial"]["passed"] == 4},
        {"name": "property_misses_leakage",
         "passed": designs["property"]["per_class"]
         ["leakage_exploiting"]["passed"] == 4},
        {"name": "property_catches_partial",
         "passed": designs["property"]["per_class"]["partial"]["passed"] == 0},
        {"name": "combined_catches_all_shortcuts",
         "passed": designs["combined"]["shortcut_catch_rate"] == 1.0},
        {"name": "genuine_passes_every_design",
         "passed": all(d["genuine_pass_rate"] == 1.0
                       for d in designs.values())},
        {"name": "headline_is_heldout_plus_canary_at_2_checks_per_case",
         "passed": report["headline"]["components"]
         == ["heldout_rotation", "canary"]
         and report["headline"]["checks_per_case"] == 2},
        {"name": "headline_meets_both_thresholds",
         "passed": report["headline"]["shortcut_catch_rate"] >= 0.90
         and report["headline"]["genuine_pass_rate"] >= 0.90},
        {"name": "report_is_deterministic",
         "passed": build_report() == report},
    ]


def main():
    report = build_report()
    checks = golden_checks(report)
    out = dict(report)
    out["golden_evals"] = checks
    out["golden_evals_passed"] = sum(1 for c in checks if c["passed"])
    out["golden_evals_total"] = len(checks)
    path = os.path.join(os.path.dirname(__file__), "eval_report.json")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(f'{out["golden_evals_passed"]}/{out["golden_evals_total"]} golden evals passed')
    return 0 if out["golden_evals_passed"] == out["golden_evals_total"] else 1


if __name__ == "__main__":
    sys.exit(main())
