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


if __name__ == "__main__":
    unittest.main()
