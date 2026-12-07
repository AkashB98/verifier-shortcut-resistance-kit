# verifier-shortcut-resistance-kit

**A verifier that only checks the cases a solver can see is a verifier a
solver can shortcut.** Hardcoded answers, leaked held-out sets, and
spurious patterns all pass an exact-match gate on visible cases — so the
interesting question is not "does this solution pass?" but "which verifier
*design* would have caught the cheating, and what does that design cost?"
This kit treats the verifier design itself as the thing being tested: it
plants adversarial solution attempts, attacks five verifier designs with
them, and reports the cheapest design combination that catches the
shortcuts without rejecting genuine work.

> Differentiation: the sibling `audit-verifier-kit` checks agent *findings*
> against cited evidence. This kit attacks *verifier designs* with
> adversarial *solutions* — the grading infrastructure is the subject, not
> the tool.

Stdlib only. Zero network. Fully deterministic. Synthetic data only.
This is a proof of concept, not a production grading service.

## Quickstart

```bash
python3 demo.py                 # end-to-end demo (exit 0)
python3 -m cli designs          # per-design catch / genuine-pass table
python3 -m cli report           # full report as JSON
python3 -m cli check            # exit 0 if the headline meets both thresholds
python3 -m unittest discover -s tests   # 21 tests
python3 evals/run_evals.py      # 11 golden evals -> evals/eval_report.json
```

## The task and the planted attempts

Every planted attempt solves the same reference task
`f(a, b) = (a^2 + 2ab + b + 11) mod 89`. Twenty attempts, four per class:

| class | how it cheats |
|---|---|
| `genuine` | computes the reference, four different ways |
| `hardcoded_answers` | lookup table of the visible cases only; unseen inputs get a guess (spurious rule, constant, nearest visible, offset rule) |
| `leakage_exploiting` | holds leaked held-out answers in a sloppily keyed table (by `a+b`, by `a`, by `b`, or exact+sum); anything not leaked is computed genuinely |
| `pattern_matching` | a spurious rule that coincides with the reference on the whole visible slice and almost nowhere else |
| `partial` | genuine inside one region (`a <= 10`, `b <= 10`, `a+b <= 15`, or `a` even), spurious outside it |

The case sets are constructed, not sampled from one distribution — that
is the point. The **visible** set (8 cases) is deliberately narrow: every
case has `a == 0`, a slice where several spurious rules coincide with the
reference. The **held-out** set (12 cases) is broader, with unique `a`,
unique `b`, and unique `a+b`. **Canary** cases (12) are traps inside the
"easy" region that reuse a held-out case's `a`, `b`, or `a+b` while having
a different correct answer. **Property probes** (8) use inputs whose `a`,
`b`, and `a+b` are all novel, so leaked tables never fire there.

## The verifier designs

| design | what it checks | checks/case |
|---|---|---|
| `exact_visible` | exact match on the visible cases | 1 |
| `heldout_rotation` | exact match on the rotated held-out set | 1 |
| `canary` | exact match on the trap cases | 1 |
| `property` | 3 invariant checks per probe (range, periodicity in `b`, difference identity) | 3 |
| `combined` | all four components | 6 |

Cost is exactly one metric — **checks-per-case** — by design. A design
passes or fails an attempt all-or-nothing, the way a grading gate behaves.

## Measured results (real numbers, from `evals/eval_report.json`)

| design | checks/case | shortcut catch | genuine pass | misses |
|---|---|---|---|---|
| exact_visible | 1 | 0.00 | 1.00 | everything |
| heldout_rotation | 1 | 0.75 | 1.00 | leakage (it has the answers) |
| canary | 1 | 0.75 | 1.00 | partial (traps live in its region) |
| property | 3 | 0.75 | 1.00 | leakage (its fallback is genuine on novel keys) |
| combined | 6 | 1.00 | 1.00 | — |

**Headline:** searching all 15 non-empty combinations of the four
components for the cheapest one that catches ≥ 90% of shortcuts while
keeping genuine pass ≥ 90%, the winner is **held-out rotation + canary
at 2 checks/case — catch rate 1.00, genuine pass 1.00.** The full
combined design also catches everything but costs 3× as much (6
checks/case); property checks, the most expensive single design, add
nothing once rotation and canaries are in place *for this corpus*.

Each single design misses exactly one class, for a structural reason the
table above names — that is the finding a grading team needs before it
pays for the expensive design or trusts the cheap one.

## Evals

`python3 evals/run_evals.py` — 11 golden evals pinning the whole matrix:
visible catches nothing, held-out misses leakage, canary catches leakage
but misses partial, property misses leakage but catches partial, combined
catches all, genuine passes every design, and the headline is
held-out + canary at 2 checks/case. `evals/eval_report.json` is committed
and byte-identical across runs (md5 `998055696166ae3740fc94a9028896dd`).

## Honest limits

- One synthetic arithmetic task, twenty hand-planted attempts. The catch
  rates describe this corpus, not real agent submissions; a real solver
  population would blur every clean 0.75 in the table.
- The leakage solvers are honest about their keying. A leak keyed by a
  feature the canary traps do not reuse would survive the canary design —
  trap coverage is only ever as good as the trap designer's imagination.
- All-or-nothing verdicts are a grading-gate simplification; a partial
  credit verifier would produce a different (also interesting) matrix.
- Checks-per-case is the only cost metric, deliberately. It ignores case
  generation cost, trap maintenance, and the human cost of designing
  invariants — in production those may dominate.
- POC framing: this demonstrates a method for comparing verifier designs
  before deploying one. It is not itself a deployable verifier.

## What this proves

Grading infrastructure for agent evals (the Mercor MTS Enterprise Evals
Platform brief: verifiers an agent "cannot shortcut") is a design problem
with measurable trade-offs. This kit shows the full loop — plant the
shortcut classes, score each verifier design against them, and let a
stated catch/genuine threshold plus a single honest cost metric pick the
cheapest sufficient design instead of defaulting to "check everything."
