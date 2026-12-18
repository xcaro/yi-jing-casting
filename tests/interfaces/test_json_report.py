import json
import unittest
from datetime import datetime, timedelta, timezone

from yi_jing.application.reading import ReadingBuilder
from yi_jing.domain.config import REPORT_SECTION_KEYS
from yi_jing.domain.models import CastLineResult, Hexagram, ReadingReport
from yi_jing.domain.probability import casting_statistics
from yi_jing.domain.rules import BranchRelationPolicy
from yi_jing.infrastructure.calendar import SwissEphemerisCalendarProvider
from yi_jing.interfaces.json_report import SCHEMA_VERSION, JsonReportRenderer

REFERENCE_TIME = datetime(
    2026, 8, 22, 12, tzinfo=timezone(timedelta(hours=7))
)


class JsonReportRendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = (9, 7, 8, 6, 7, 8)
        calendar = SwissEphemerisCalendarProvider().for_timestamp(REFERENCE_TIME)
        reading = ReadingBuilder().build(Hexagram.from_values(cls.values), calendar)
        coins = {
            6: (False, False, False),
            7: (True, False, False),
            8: (True, True, False),
            9: (True, True, True),
        }
        casting = tuple(CastLineResult(value, coins[value]) for value in cls.values)
        cls.report = ReadingReport(reading, casting, casting_statistics())

    def render(self, sections=None):
        return json.loads(JsonReportRenderer().render(self.report, sections))

    def test_schema_is_versioned_unicode_and_grouped_by_provenance(self):
        document = self.render()
        self.assertEqual(document["schema_version"], SCHEMA_VERSION)
        self.assertEqual(
            set(document),
            {"schema_version", "facts", "rule_inferences"},
        )
        self.assertEqual(
            document["facts"]["primary_hexagram"]["metadata"]["name_vi"],
            "Thủy Trạch Tiết",
        )
        self.assertEqual(document["facts"]["casting"][0]["coins"], [True] * 3)

    def test_optional_derived_and_statistics_sections_are_default_off(self):
        default = self.render()
        self.assertNotIn("derived_hexagrams", default["facts"])
        self.assertNotIn("casting_statistics", default["facts"])

        enabled = self.render(
            {"derived_hexagrams": True, "casting_statistics": True}
        )
        derived = enabled["facts"]["derived_hexagrams"]
        self.assertEqual(
            [item["changed_position"] for item in derived["single_line_changes"]],
            [1, 4],
        )
        statistics = enabled["facts"]["casting_statistics"]
        self.assertEqual(statistics["moving_line"]["numerator"], 1)
        self.assertEqual(statistics["moving_line"]["denominator"], 4)
        self.assertIn("audit", statistics["audit_note"])

    def test_disabled_sections_are_omitted_but_schema_remains_valid(self):
        disabled = {key: False for key in REPORT_SECTION_KEYS}
        document = self.render(disabled)
        self.assertEqual(document["facts"], {})
        self.assertEqual(document["rule_inferences"], {})
        self.assertEqual(set(document), {"schema_version", "facts", "rule_inferences"})

    def test_bare_reading_has_empty_coin_history_and_keeps_exact_statistics(self):
        sections = {key: key in ("casting", "casting_statistics") for key in REPORT_SECTION_KEYS}
        rendered = JsonReportRenderer().render(self.report.reading, sections)
        self.assertTrue(rendered.endswith("\n"))
        document = json.loads(rendered)
        self.assertEqual(document["facts"]["casting"], [])
        self.assertEqual(
            document["facts"]["casting_statistics"]["no_moving_lines"],
            {"numerator": 729, "denominator": 4096, "decimal": 729 / 4096},
        )
        self.assertEqual(document["rule_inferences"], {})

    def test_comparison_keeps_both_rows_even_when_tables_are_hidden(self):
        facts = self.render()["facts"]
        expected = [
            {"position": row["position"], "moving": row["value"] in (6, 9),
             "primary": row, "changed": changed}
            for row, changed in zip(facts["primary_lines"], facts["changed_lines"])
        ]
        self.assertEqual(facts["line_comparison"], expected)
        only_comparison = {key: key == "line_comparison" for key in REPORT_SECTION_KEYS}
        self.assertEqual(self.render(only_comparison)["facts"], {"line_comparison": expected})

    def test_hidden_movement_status_agrees_across_report_sections(self):
        reading = ReadingBuilder().build(
            Hexagram.from_values((6, 6, 7, 8, 6, 7)),
            self.report.reading.calendar,
            branch_policy=BranchRelationPolicy(count_hidden_moving=False),
        )
        data = json.loads(JsonReportRenderer().render(reading))["rule_inferences"]
        relations = data["branch_relations"]
        self.assertFalse(relations["count_hidden_moving"])
        self.assertTrue(data["primary_line_time_statuses"][3]["status"]["hidden_moving"])
        fire = next(h for h in relations["three_harmonies"] if h["element"] == "Hỏa")
        self.assertFalse(fire["formed"])
        self.assertTrue(next(m for m in fire["members"] if m["position"] == 4)["hidden_moving"])

    def test_every_enabled_section_maps_to_structured_data(self):
        all_disabled = {key: False for key in REPORT_SECTION_KEYS}
        expected_groups = {
            "casting": ("facts", "casting"),
            "casting_statistics": ("facts", "casting_statistics"),
            "header": ("facts", "title"),
            "ganzhi": ("facts", "calendar"),
            "primary_hexagram": ("facts", "primary_hexagram"),
            "changed_hexagram": ("facts", "changed_hexagram"),
            "derived_hexagrams": ("facts", "derived_hexagrams"),
            "moving_lines": ("facts", "moving_positions"),
            "primary_lines": ("facts", "primary_lines"),
            "primary_line_time_statuses": (
                "rule_inferences",
                "primary_line_time_statuses",
            ),
            "changed_lines": ("facts", "changed_lines"),
            "line_comparison": ("facts", "line_comparison"),
            "moving_line_relations": ("rule_inferences", "moving_line_relations"),
            "branch_relations": ("rule_inferences", "branch_relations"),
            "hidden_spirits": ("rule_inferences", "hidden_spirits"),
            "time_influences": ("facts", "time_influences"),
            "legend": ("facts", "legend"),
        }
        self.assertEqual(set(expected_groups), set(REPORT_SECTION_KEYS))
        for section, (group, key) in expected_groups.items():
            with self.subTest(section=section):
                document = self.render({**all_disabled, section: True})
                self.assertIn(key, document[group])


if __name__ == "__main__":
    unittest.main()
