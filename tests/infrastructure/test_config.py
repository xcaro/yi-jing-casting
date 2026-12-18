import json
import tempfile
import unittest
from pathlib import Path

from yi_jing.domain.config import REPORT_SECTION_KEYS, ReportSections
from yi_jing.infrastructure.config import JsonReportConfigLoader


class JsonReportConfigLoaderTests(unittest.TestCase):
    def write_config(self, value):
        file = tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=".json", delete=False
        )
        with file:
            json.dump(value, file, ensure_ascii=False)
        path = Path(file.name)
        self.addCleanup(path.unlink, missing_ok=True)
        return path

    def test_loader_returns_domain_object(self):
        path = self.write_config({"report_sections": {"casting": False}})

        sections = JsonReportConfigLoader().load(path)
        self.assertIsInstance(sections, ReportSections)
        self.assertFalse(sections.casting)
        self.assertTrue(sections.header)

    def test_full_config_lists_and_enables_every_section(self):
        expected = {key: True for key in REPORT_SECTION_KEYS}
        sections = JsonReportConfigLoader().load(
            self.write_config({"report_sections": expected})
        )
        self.assertEqual(sections.to_dict(), expected)

    def test_partial_config_inherits_enabled_defaults(self):
        sections = JsonReportConfigLoader().load(
            self.write_config({"report_sections": {"header": False}})
        )
        self.assertFalse(sections.header)
        self.assertTrue(sections.ganzhi)

    def test_unknown_section_is_rejected(self):
        path = self.write_config({"report_sections": {"typo": False}})
        with self.assertRaisesRegex(ValueError, "typo"):
            JsonReportConfigLoader().load(path)

    def test_non_boolean_section_value_is_rejected(self):
        path = self.write_config({"report_sections": {"header": "false"}})
        with self.assertRaisesRegex(ValueError, "true/false"):
            JsonReportConfigLoader().load(path)

    def test_missing_section_object_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "report_sections"):
            JsonReportConfigLoader().load(self.write_config({}))

    def test_explicit_null_cannot_enable_the_defaults(self):
        with self.assertRaisesRegex(ValueError, "report_sections"):
            JsonReportConfigLoader().load(self.write_config({"report_sections": None}))

    def test_duplicate_keys_cannot_silently_change_the_report(self):
        path = self.write_config({})
        path.write_text('{"report_sections":{"casting":false,"casting":true}}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "casting"):
            JsonReportConfigLoader().load(path)

    def test_shipped_config_matches_the_api_defaults(self):
        self.assertEqual(JsonReportConfigLoader().load(), ReportSections())

    def test_unknown_top_level_key_is_rejected(self):
        path = self.write_config({"report_sections": {}, "extra": True})
        with self.assertRaisesRegex(ValueError, "extra"):
            JsonReportConfigLoader().load(path)

    def test_malformed_json_and_missing_file_are_rejected(self):
        malformed = tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=".json", delete=False
        )
        with malformed:
            malformed.write("{")
        malformed_path = Path(malformed.name)
        self.addCleanup(malformed_path.unlink, missing_ok=True)

        loader = JsonReportConfigLoader()
        with self.assertRaisesRegex(ValueError, "JSON không hợp lệ"):
            loader.load(malformed_path)
        with self.assertRaisesRegex(ValueError, "Không đọc được"):
            loader.load(malformed_path.with_name("missing-config.json"))


if __name__ == "__main__":
    unittest.main()
