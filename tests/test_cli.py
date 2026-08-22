import io
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import iching
from report_config import REPORT_SECTION_KEYS


class IChingCliTests(unittest.TestCase):
    def test_zi_boundary_is_the_default(self):
        argv = [
            "iching.py",
            "--time",
            "2026-08-22 23:30:00+07:00",
        ]
        with (
            patch.object(sys, "argv", argv),
            patch.object(iching, "cast_line", return_value=(7, [True, False, False])),
            patch.object(iching, "print_report") as print_report,
            redirect_stdout(io.StringIO()),
        ):
            iching.main()

        print_report.assert_called_once()
        self.assertEqual(print_report.call_args.kwargs["day_boundary"], "zi")
        self.assertEqual(print_report.call_args.kwargs["day_clash_policy"], "strength")
        self.assertEqual(
            print_report.call_args.kwargs["report_sections"],
            {key: True for key in REPORT_SECTION_KEYS},
        )

    def test_midnight_boundary_can_be_selected(self):
        argv = [
            "iching.py",
            "--time",
            "2026-08-22 23:30:00+07:00",
            "--day-boundary",
            "midnight",
        ]
        with (
            patch.object(sys, "argv", argv),
            patch.object(iching, "cast_line", return_value=(8, [False, True, True])),
            patch.object(iching, "print_report") as print_report,
            redirect_stdout(io.StringIO()),
        ):
            iching.main()

        print_report.assert_called_once()
        self.assertEqual(print_report.call_args.kwargs["day_boundary"], "midnight")

    def test_day_clash_policy_can_be_selected(self):
        argv = ["iching.py", "--day-clash-policy", "clash-only"]
        with (
            patch.object(sys, "argv", argv),
            patch.object(iching, "cast_line", return_value=(7, [True, False, False])),
            patch.object(iching, "print_report") as print_report,
            redirect_stdout(io.StringIO()),
        ):
            iching.main()

        self.assertEqual(print_report.call_args.kwargs["day_clash_policy"], "clash-only")


if __name__ == "__main__":
    unittest.main()
