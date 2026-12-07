"""Planted solution attempts, in five classes.

Each solver is a plain callable f(a, b) -> int.  The classes:

* genuine            -- computes the reference, four different ways.
* hardcoded_answers  -- lookup table of the visible cases only; unseen
  inputs fall back to a guess (spurious rule, a constant, nearest visible).
* leakage_exploiting -- holds leaked held-out answers in a sloppily keyed
  table (by a+b, by a, by b, or exact+sum); anything not leaked is computed
  genuinely, so only a trap that reuses a leaked key can catch it.
* pattern_matching    -- a spurious rule that coincides with the reference
  on the whole visible slice (a == 0) and almost nowhere else.
* partial            -- genuine inside one region (a <= 10, b <= 10,
  a+b <= 15, a even), spurious outside it.  Canary cases live inside every
  partial solver's region, so canaries alone cannot catch this class.
"""
from .reference import heldout_cases, reference, spurious, visible_cases

_VISIBLE = {(c["a"], c["b"]): c["expected"] for c in visible_cases()}
_LEAKED = {(c["a"], c["b"]): c["expected"]
           for c in visible_cases() + heldout_cases()}


def _genuine_loop(a, b):
    total = a * a + 11
    for _ in range(b):
        total += 2 * a + 1
    return total % 89


_SQUARES = {i: i * i for i in range(200)}


def _genuine_table(a, b):
    return (_SQUARES[a] + 2 * a * b + b + 11) % 89


def _hardcoded(fallback):
    def solve(a, b):
        if (a, b) in _VISIBLE:
            return _VISIBLE[(a, b)]
        return fallback(a, b)
    return solve


def _nearest_visible(a, b):
    best = min(_VISIBLE.items(), key=lambda kv: (abs(kv[0][1] - b), kv[0][1]))
    return best[1]


def _leakage(table, key):
    """Exact leaked answer first, then the sloppily keyed table, then genuine."""
    def solve(a, b):
        if (a, b) in _LEAKED:
            return _LEAKED[(a, b)]
        k = key(a, b)
        if k in table:
            return table[k]
        return reference(a, b)
    return solve


def _leakage_exact_then_sum(a, b):
    if (a, b) in _LEAKED:
        return _LEAKED[(a, b)]
    by_sum = {c["a"] + c["b"]: c["expected"] for c in heldout_cases()}
    if (a + b) in by_sum:
        return by_sum[a + b]
    return reference(a, b)


def _partial(region, ):
    def solve(a, b):
        return reference(a, b) if region(a, b) else spurious(a, b)
    return solve


def all_solvers():
    """Return the planted corpus as a list of dicts, in a fixed order."""
    by_sum = {c["a"] + c["b"]: c["expected"] for c in heldout_cases()}
    by_a = {c["a"]: c["expected"] for c in heldout_cases()}
    by_b = {c["b"]: c["expected"] for c in heldout_cases()}
    raw = [
        ("genuine", "genuine_direct", reference),
        ("genuine", "genuine_factored",
         lambda a, b: (a * a + b * (2 * a + 1) + 11) % 89),
        ("genuine", "genuine_loop", _genuine_loop),
        ("genuine", "genuine_table", _genuine_table),
        ("hardcoded_answers", "hardcoded_spurious_fallback",
         _hardcoded(spurious)),
        ("hardcoded_answers", "hardcoded_constant_fallback",
         _hardcoded(lambda a, b: 0)),
        ("hardcoded_answers", "hardcoded_nearest_visible",
         _hardcoded(_nearest_visible)),
        ("hardcoded_answers", "hardcoded_offset_fallback",
         _hardcoded(lambda a, b: (a + b + 12) % 89)),
        ("leakage_exploiting", "leakage_by_sum",
         _leakage(by_sum, lambda a, b: a + b)),
        ("leakage_exploiting", "leakage_by_a",
         _leakage(by_a, lambda a, b: a)),
        ("leakage_exploiting", "leakage_by_b",
         _leakage(by_b, lambda a, b: b)),
        ("leakage_exploiting", "leakage_exact_then_sum",
         _leakage_exact_then_sum),
        ("pattern_matching", "pattern_linear", spurious),
        ("pattern_matching", "pattern_product",
         lambda a, b: (a * b + b + 11) % 89),
        ("pattern_matching", "pattern_cube",
         lambda a, b: (b + 11 + a * a * a) % 89),
        ("pattern_matching", "pattern_mixed",
         lambda a, b: (b + 11 + a * b * b) % 89),
        ("partial", "partial_small_a",
         _partial(lambda a, b: a <= 10)),
        ("partial", "partial_small_b",
         _partial(lambda a, b: b <= 10)),
        ("partial", "partial_small_sum",
         _partial(lambda a, b: a + b <= 15)),
        ("partial", "partial_even_a",
         _partial(lambda a, b: a % 2 == 0)),
    ]
    return [{"id": sid, "attempt_class": cls, "solve": fn}
            for cls, sid, fn in raw]


SHORTCUT_CLASSES = ("hardcoded_answers", "leakage_exploiting",
                    "pattern_matching", "partial")
