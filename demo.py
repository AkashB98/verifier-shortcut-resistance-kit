"""End-to-end demo: score every verifier design against the planted corpus
and assert the headline combination meets both stated thresholds."""
import sys

from verifier_shortcut_resistance_kit.report import build_report
from verifier_shortcut_resistance_kit.verifiers import (
    CATCH_THRESHOLD, GENUINE_THRESHOLD)


def main():
    report = build_report()
    print("Verifier designs vs planted shortcut attempts")
    for d in report["designs"]:
        print(f'  {d["id"]:<18} checks/case={d["checks_per_case"]} '
              f'shortcut_catch={d["shortcut_catch_rate"]:.2f} '
              f'genuine_pass={d["genuine_pass_rate"]:.2f}')
    head = report["headline"]
    print(f'Headline: {"+".join(head["components"])} at '
          f'{head["checks_per_case"]} checks/case catches '
          f'{head["shortcut_catch_rate"]:.0%} of shortcuts while keeping '
          f'genuine pass at {head["genuine_pass_rate"]:.0%} '
          f'(thresholds: catch >= {CATCH_THRESHOLD:.0%}, '
          f'genuine >= {GENUINE_THRESHOLD:.0%}).')
    assert head["shortcut_catch_rate"] >= CATCH_THRESHOLD
    assert head["genuine_pass_rate"] >= GENUINE_THRESHOLD
    print("demo OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
