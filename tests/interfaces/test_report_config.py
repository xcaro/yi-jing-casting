import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import iching
from report import print_report
from report_config import (
    REPORT_SECTION_KEYS,
    load_report_sections,
    normalize_report_sections,
)


SECTION_MARKERS = {
    "header": "KINH DỊCH — TAM TIỀN LỤC HÀO",
    "ganzhi": "CAN CHI\n",
    "primary_hexagram": "QUẺ CHỦ — Thủy Trạch Tiết (水澤節)",
    "changed_hexagram": "QUẺ BIẾN — Trạch Thủy Khốn (澤水困)",
    "moving_lines": "HÀO ĐỘNG\n",
    "primary_lines": "LỤC HÀO QUẺ CHỦ — SƠ → THƯỢNG",
    "changed_lines": "LỤC HÀO QUẺ BIẾN — SƠ → THƯỢNG",
    "line_comparison": "ĐỐI CHIẾU HÀO CHỦ → HÀO BIẾN",
    "moving_line_relations": "QUAN HỆ HÀO ĐỘNG → HÀO BIẾN",
    "time_influences": "THỜI LỆNH / NHẬT NGUYỆT",
    "legend": "Ký hiệu: ○ Lão dương",
}


class ReportConfigLoaderTests(unittest.TestCase):
    def write_config(self, value):
        file = tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=".json", delete=False
        )
        with file:
            json.dump(value, file, ensure_ascii=False)
        path = Path(file.name)
        self.addCleanup(path.unlink, missing_ok=True)
        return path

    def test_full_config_lists_and_enables_every_section(self):
        expected = {key: True for key in REPORT_SECTION_KEYS}
        path = self.write_config({"report_sections": expected})
        sections = load_report_sections(path)
        self.assertEqual(tuple(sections), REPORT_SECTION_KEYS)
        self.assertEqual(sections, expected)

    def test_partial_config_inherits_enabled_defaults(self):
        path = self.write_config({"report_sections": {"header": False}})
        sections = load_report_sections(path)
        self.assertFalse(sections["header"])
        self.assertTrue(sections["ganzhi"])

    def test_unknown_section_is_rejected(self):
        path = self.write_config({"report_sections": {"typo": False}})
        with self.assertRaisesRegex(ValueError, "typo"):
            load_report_sections(path)

    def test_non_boolean_section_value_is_rejected(self):
        path = self.write_config({"report_sections": {"header": "false"}})
        with self.assertRaisesRegex(ValueError, "true/false"):
            load_report_sections(path)

    def test_missing_section_object_is_rejected(self):
        path = self.write_config({})
        with self.assertRaisesRegex(ValueError, "report_sections"):
            load_report_sections(path)

    def test_unknown_top_level_key_is_rejected(self):
        path = self.write_config({"report_sections": {}, "extra": True})
        with self.assertRaisesRegex(ValueError, "extra"):
            load_report_sections(path)

    def test_malformed_json_and_missing_file_are_rejected(self):
        malformed = tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=".json", delete=False
        )
        with malformed:
            malformed.write("{")
        malformed_path = Path(malformed.name)
        self.addCleanup(malformed_path.unlink, missing_ok=True)

        with self.assertRaisesRegex(ValueError, "JSON không hợp lệ"):
            load_report_sections(malformed_path)
        with self.assertRaisesRegex(ValueError, "Không đọc được"):
            load_report_sections(malformed_path.with_name("missing-config.json"))


class ReportSectionToggleTests(unittest.TestCase):
    def render(self, sections):
        dt = datetime(2026, 8, 22, 12, tzinfo=timezone(timedelta(hours=7)))
        output = io.StringIO()
        with redirect_stdout(output):
            print_report([9, 7, 8, 6, 7, 8], dt, report_sections=sections)
        return output.getvalue()

    def test_report_api_defaults_to_every_section_enabled(self):
        report = self.render(None)
        for section, marker in SECTION_MARKERS.items():
            with self.subTest(section=section):
                self.assertIn(marker, report)

    def test_every_report_section_can_be_enabled_individually(self):
        all_disabled = {key: False for key in REPORT_SECTION_KEYS}
        for section, marker in SECTION_MARKERS.items():
            sections = {**all_disabled, section: True}
            with self.subTest(section=section):
                self.assertIn(marker, self.render(sections))

    def test_every_top_level_section_has_an_empty_line_before_it(self):
        all_disabled = {key: False for key in REPORT_SECTION_KEYS}
        for section in SECTION_MARKERS:
            sections = {**all_disabled, section: True}
            with self.subTest(section=section):
                self.assertTrue(self.render(sections).startswith("\n"))

    def test_every_report_section_can_be_disabled_individually(self):
        all_enabled = {key: True for key in REPORT_SECTION_KEYS}
        for section, marker in SECTION_MARKERS.items():
            sections = {**all_enabled, section: False}
            with self.subTest(section=section):
                self.assertNotIn(marker, self.render(sections))

    def test_all_report_sections_disabled_produces_no_report_output(self):
        sections = {key: False for key in REPORT_SECTION_KEYS}
        self.assertEqual(self.render(sections), "")

    def test_primary_line_time_statuses_can_be_hidden_without_hiding_table(self):
        report = self.render({"primary_line_time_statuses": False})
        self.assertIn("LỤC HÀO QUẺ CHỦ — SƠ → THƯỢNG", report)
        self.assertNotIn("Nhật–Nguyệt:", report)

    def test_primary_line_time_statuses_are_enabled_by_default(self):
        report = self.render(None)
        self.assertEqual(report.count("Nhật–Nguyệt:"), 6)

    def test_invalid_direct_api_config_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown"):
            normalize_report_sections({"unknown": False})


class ConfigCliTests(unittest.TestCase):
    def test_custom_config_hides_casting_and_is_forwarded_to_report(self):
        config = tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=".json", delete=False
        )
        with config:
            json.dump({"report_sections": {"casting": False}}, config)
        config_path = Path(config.name)
        self.addCleanup(config_path.unlink, missing_ok=True)
        argv = ["iching.py", "--config", str(config_path)]
        output = io.StringIO()

        with (
            patch.object(sys, "argv", argv),
            patch.object(iching, "cast_line", return_value=(7, [True, False, False])),
            patch.object(iching, "print_report") as print_report_mock,
            redirect_stdout(output),
        ):
            iching.main()

        self.assertEqual(output.getvalue(), "")
        sections = print_report_mock.call_args.kwargs["report_sections"]
        self.assertFalse(sections["casting"])
        self.assertTrue(sections["header"])

    def test_invalid_cli_config_is_reported_as_parser_error(self):
        argv = ["iching.py", "--config", "/definitely/missing/config.json"]
        with (
            patch.object(sys, "argv", argv),
            redirect_stderr(io.StringIO()),
            self.assertRaises(SystemExit) as error,
        ):
            iching.main()
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
