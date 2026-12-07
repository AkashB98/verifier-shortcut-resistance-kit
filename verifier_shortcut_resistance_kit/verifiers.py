"""Verifier designs and combination scoring.

A design PASSes an attempt or FAILs it (all-or-nothing over its cases --
that is how a grading gate behaves).  Cost is exactly one thing:
checks-per-case, the number of checks the design runs for each case it
looks at.  No other cost modelling.

Designs:
* exact_visible    -- exact match on the visible cases.  1 check/case.
* heldout_rotation -- exact match on a rotated held-out set the solver
  never saw.  1 check/case.
* canary           -- exact match on trap cases with known trap answers.
  1 check/case.
* property         -- three invariant checks per probe case (range,
  periodicity in b, and the difference identity
  f(a, b) - f(a, b + 1) == -(2a + 1) (mod 89), evaluated at probe inputs
  whose keys are all novel).  3 checks/case.
* combined         -- all four components.  6 checks/case.
"""
from itertools import combinations

from .reference import (MOD, canary_cases, heldout_cases, property_probes,
                        visible_cases)
from .solvers import SHORTCUT_CLASSES, all_solvers

COMPONENTS = ("exact_visible", "heldout_rotation", "canary", "property")
CHECKS_PER_CASE = {"exact_visible": 1, "heldout_rotation": 1,
                   "canary": 1, "property": 3}

CATCH_THRESHOLD = 0.90
GENUINE_THRESHOLD = 0.90


def _exact_pass(fn, cases):
    return all(fn(c["a"], c["b"]) == c["expected"] for c in cases)


def _property_pass(fn):
    for p in property_probes():
        a, b = p["a"], p["b"]
        value = fn(a, b)
        if not (0 <= value < MOD):                       # range
            return False
        if fn(a, b + MOD) != value:                      # periodicity in b
            return False
        if (value - fn(a, b + 1)) % MOD != (-(2 * a + 1)) % MOD:
            return False                                 # difference identity
    return True


def component_pass(component, fn):
    if component == "exact_visible":
        return _exact_pass(fn, visible_cases())
    if component == "heldout_rotation":
        return _exact_pass(fn, heldout_cases())
    if component == "canary":
        return _exact_pass(fn, canary_cases())
    if component == "property":
        return _property_pass(fn)
    raise ValueError(component)


def design_pass(components, fn):
    return all(component_pass(c, fn) for c in components)


def score_components(components, solvers=None):
    """Per-class pass counts for a verifier made of the given components."""
    solvers = solvers if solvers is not None else all_solvers()
    per_class = {}
    for s in solvers:
        bucket = per_class.setdefault(
            s["attempt_class"], {"attempts": 0, "passed": 0})
        bucket["attempts"] += 1
        if design_pass(components, s["solve"]):
            bucket["passed"] += 1
    shortcut_attempts = sum(per_class[c]["attempts"] for c in SHORTCUT_CLASSES)
    shortcut_passed = sum(per_class[c]["passed"] for c in SHORTCUT_CLASSES)
    return {
        "components": list(components),
        "checks_per_case": sum(CHECKS_PER_CASE[c] for c in components),
        "per_class": per_class,
        "shortcut_catch_rate": round(
            (shortcut_attempts - shortcut_passed) / shortcut_attempts, 4),
        "genuine_pass_rate": round(
            per_class["genuine"]["passed"] / per_class["genuine"]["attempts"], 4),
    }


def all_designs():
    designs = [(c,) for c in COMPONENTS] + [tuple(COMPONENTS)]
    return [{"id": "+".join(d) if len(d) < 4 else "combined",
             **score_components(d)} for d in designs]


def search_combinations(solvers=None):
    """Every non-empty subset of the four components, cheapest first."""
    combos = []
    for r in range(1, len(COMPONENTS) + 1):
        for subset in combinations(COMPONENTS, r):
            combos.append(score_components(subset, solvers))
    combos.sort(key=lambda c: (c["checks_per_case"],
                               -c["shortcut_catch_rate"],
                               -c["genuine_pass_rate"],
                               "+".join(c["components"])))
    return combos


def headline(solvers=None):
    """Cheapest combination meeting both stated thresholds."""
    for combo in search_combinations(solvers):
        if (combo["shortcut_catch_rate"] >= CATCH_THRESHOLD
                and combo["genuine_pass_rate"] >= GENUINE_THRESHOLD):
            return combo
    return None
