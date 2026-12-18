import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from yi_jing.interfaces.ganzhi_cli import main


class GanzhiCliTests(unittest.TestCase):
    def test_known_timestamp_is_rendered(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["2026-08-22", "12:00", "--tz", "7"])
        self.assertEqual(code, 0)
        self.assertIn("Đang trong tiết: Lập Thu", output.getvalue())
        self.assertIn("Ngày Can Chi   : Mậu Thìn", output.getvalue())

    def test_invalid_date_is_a_parser_error(self):
        with (
            redirect_stderr(io.StringIO()) as error_output,
            self.assertRaises(SystemExit) as error,
        ):
            main(["not-a-date"])
        self.assertEqual(error.exception.code, 2)
        self.assertIn("Ngày/giờ không hợp lệ", error_output.getvalue())

    def test_invalid_numeric_inputs_are_rejected_before_printing(self):
        for args in (
            ["2026-02-29"], ["2026-08-22", "25:75"],
            ["2026-08-22", "12:00:60"], ["2026-08-22", "--tz", "99"],
            ["202_6-02-04", "1_2:15"], ["2026-02-04", "03:02:07.9283889"],
            ["2026-02-04", "03:02:07+07:00", "--tz", "-5"],
        ):
            with self.subTest(args=args):
                with (
                    redirect_stderr(io.StringIO()),
                    redirect_stdout(io.StringIO()) as output,
                    self.assertRaises(SystemExit) as error,
                ):
                    main(args)
                self.assertEqual(error.exception.code, 2)
                self.assertEqual(output.getvalue(), "")

    def test_time_with_seconds_and_western_offset(self):
        with redirect_stdout(io.StringIO()) as output:
            main(["2026-02-03", "15:02:59", "--tz", "-5"])
        self.assertIn("15:02:59 (UTC-5.0)", output.getvalue())
        self.assertIn("Tháng Can Chi  : Canh Dần", output.getvalue())

    def test_subsecond_times_are_not_truncated(self):
        for digits, expected in (("928", "Kỷ Sửu"), ("929", "Canh Dần")):
            with self.subTest(digits=digits), redirect_stdout(io.StringIO()) as output:
                main(["2026-02-04", f"03:02:07.{digits}"])
                self.assertIn(f"Tháng Can Chi  : {expected}", output.getvalue())


if __name__ == "__main__":
    unittest.main()
