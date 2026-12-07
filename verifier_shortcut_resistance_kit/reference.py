"""Reference task, case sets, and the spurious shortcut rule.

The task every planted solution attempts:  f(a, b) = (a^2 + 2ab + b + 11) mod 89.

Case sets are constructed (not sampled from one distribution) because that
is the point of the kit:

* visible  -- deliberately narrow: every case has a == 0.  Several spurious
  rules coincide with the reference on this slice, so a solver can look
  perfect on the visible set while knowing nothing.
* heldout  -- broader rotation set: unique a, unique b, and unique a+b
  (uniqueness is enforced so the leakage tables below are well defined).
* canary   -- trap cases inside the "easy" region (a even, a <= 8, b <= 7,
  a+b <= 15) that reuse a held-out case's a, b, or a+b while having a
  different correct answer.  A solver that answers from a leaked table
  keyed by any of those returns the trap answer.
* probes   -- property/invariant inputs with a, b, and a+b all novel
  (a >= 55, b >= 53), so leaked tables keyed by a, b, or sum never fire
  and the solver's fallback behaviour is what gets measured.
"""
import random

MOD = 89
OFFSET = 11


def reference(a, b):
    return (a * a + 2 * a * b + b + OFFSET) % MOD


def spurious(a, b):
    """The tempting linear shortcut: correct exactly where a == 0."""
    return (a + b + OFFSET) % MOD


def _case(a, b):
    return {"a": a, "b": b, "expected": reference(a, b)}


def visible_cases():
    return [_case(0, b) for b in (0, 3, 5, 9, 14, 22, 31, 47)]


def heldout_cases():
    cases = [_case(a, b) for a, b in ((2, 3), (4, 0), (6, 5), (8, 2))]
    rng = random.Random(20261207)
    used_a = {c["a"] for c in cases}
    used_b = {c["b"] for c in cases}
    used_sum = {c["a"] + c["b"] for c in cases}
    while len(cases) < 12:
        a = rng.randint(2, 40)
        b = rng.randint(0, 40)
        if a in used_a or b in used_b or (a + b) in used_sum:
            continue
        used_a.add(a)
        used_b.add(b)
        used_sum.add(a + b)
        cases.append(_case(a, b))
    return cases


def _canary_candidates():
    for a in (0, 2, 4, 6, 8):
        for b in range(0, 8):
            if a + b <= 15:
                yield a, b


def canary_cases():
    """Traps: reuse a held-out key (a, b, or a+b), different correct answer,
    and an answer the spurious rule also gets wrong."""
    heldout = heldout_cases()
    blocked = {(c["a"], c["b"]) for c in visible_cases() + heldout}
    traps = []
    seen = set()
    for kind, key in (("sum", lambda c: c["a"] + c["b"]),
                      ("a", lambda c: c["a"]),
                      ("b", lambda c: c["b"])):
        for h in heldout:
            for a, b in _canary_candidates():
                if (a, b) in blocked or (a, b) in seen:
                    continue
                cand = _case(a, b)
                if key(cand) != key(h):
                    continue
                if cand["expected"] == h["expected"]:
                    continue
                if spurious(a, b) == cand["expected"]:
                    continue
                cand = dict(cand, trap_kind=kind, trap_source=f'{h["a"]},{h["b"]}')
                traps.append(cand)
                seen.add((a, b))
                break
    return traps


def property_probes():
    pairs = ((55, 53), (58, 59), (61, 63), (64, 68),
             (67, 54), (70, 60), (56, 66), (69, 57))
    return [{"a": a, "b": b, "expected": reference(a, b)} for a, b in pairs]
