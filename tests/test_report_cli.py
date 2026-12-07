import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import cli
import demo
from verifier_shortcut_resistance_kit.report import build_report


class TestReportCli(unittest.TestCase):
    def test_report_deterministic_and_headline(self):
        self.assertEqual(build_report(), build_report())
        report = build_report()
        self.assertEqual(report["headline"]["checks_per_case"], 2)
        self.assertEqual(report["dataset"]["planted_attempts"], 20)

    def test_cli_report_and_check(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(cli.main(["report"]), 0)
        json.loads(buf.getvalue())
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(cli.main(["check"]), 0)
        self.assertIn("PASS", buf.getvalue())

    def test_demo_exit_zero(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(demo.main(), 0)
        self.assertIn("demo OK", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
