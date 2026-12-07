"""Assemble the deterministic eval report."""
from .reference import canary_cases, heldout_cases, property_probes, visible_cases
from .verifiers import (CATCH_THRESHOLD, GENUINE_THRESHOLD, all_designs,
                        headline, search_combinations)


def build_report():
    head = headline()
    return {
        "kit": "verifier-shortcut-resistance-kit",
        "task": "f(a, b) = (a^2 + 2ab + b + 11) mod 89",
        "thresholds": {
            "shortcut_catch_rate_min": CATCH_THRESHOLD,
            "genuine_pass_rate_min": GENUINE_THRESHOLD,
            "cost_metric": "checks_per_case",
        },
        "dataset": {
            "visible_cases": len(visible_cases()),
            "heldout_cases": len(heldout_cases()),
            "canary_cases": len(canary_cases()),
            "canary_trap_kinds": sorted({c["trap_kind"] for c in canary_cases()}),
            "property_probes": len(property_probes()),
            "planted_attempts": 20,
            "attempts_per_class": 4,
        },
        "designs": all_designs(),
        "combinations_considered": len(search_combinations()),
        "headline": {
            "components": head["components"],
            "checks_per_case": head["checks_per_case"],
            "shortcut_catch_rate": head["shortcut_catch_rate"],
            "genuine_pass_rate": head["genuine_pass_rate"],
        },
    }
