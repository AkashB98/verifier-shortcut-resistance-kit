"""CLI: python3 -m cli {report|designs|check|demo}"""
import argparse
import json
import sys

from verifier_shortcut_resistance_kit.report import build_report
from verifier_shortcut_resistance_kit.verifiers import (
    CATCH_THRESHOLD, GENUINE_THRESHOLD)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="cli")
    parser.add_argument("command", choices=("report", "designs", "check", "demo"))
    args = parser.parse_args(argv)
    report = build_report()

    if args.command == "report":
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0
    if args.command == "designs":
        for d in report["designs"]:
            print(f'{d["id"]}: checks/case={d["checks_per_case"]} '
                  f'shortcut_catch={d["shortcut_catch_rate"]} '
                  f'genuine_pass={d["genuine_pass_rate"]}')
        return 0
    head = report["headline"]
    print(f'headline: {"+".join(head["components"])} '
          f'checks/case={head["checks_per_case"]} '
          f'shortcut_catch={head["shortcut_catch_rate"]} '
          f'genuine_pass={head["genuine_pass_rate"]}')
    ok = (head["shortcut_catch_rate"] >= CATCH_THRESHOLD
          and head["genuine_pass_rate"] >= GENUINE_THRESHOLD)
    print("PASS" if ok else "FAIL")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
