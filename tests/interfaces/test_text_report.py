import unittest
from datetime import datetime, timedelta, timezone

from yi_jing.application.reading import ReadingBuilder
from yi_jing.domain.config import REPORT_SECTION_KEYS, ReportSections
from yi_jing.domain.models import CastLineResult, Hexagram, ReadingReport
from yi_jing.domain.probability import casting_statistics
from yi_jing.infrastructure.calendar import SwissEphemerisCalendarProvider
from yi_jing.interfaces.text_report import TextReportRenderer


REFERENCE_TIME = datetime(
    2026, 8, 22, 12, tzinfo=timezone(timedelta(hours=7))
)

SECTION_MARKERS = {
    "header": "KINH DỊCH — TAM TIỀN LỤC HÀO",
    "ganzhi": "CAN CHI\n",
    "primary_hexagram": "QUẺ CHỦ — Thủy Trạch Tiết (水澤節)",
    "changed_hexagram": "QUẺ BIẾN — Trạch Thủy Khốn (澤水困)",
    "derived_hexagrams": "QUẺ DẪN XUẤT CẤU TRÚC",
    "moving_lines": "HÀO ĐỘNG\n",
    "primary_lines": "LỤC HÀO QUẺ CHỦ — SƠ → THƯỢNG",
    "changed_lines": "LỤC HÀO QUẺ BIẾN — SƠ → THƯỢNG",
    "line_comparison": "ĐỐI CHIẾU HÀO CHỦ → HÀO BIẾN",
    "moving_line_relations": "QUAN HỆ HÀO ĐỘNG → HÀO BIẾN",
    "branch_relations": "QUAN HỆ ĐỊA CHI TOÀN QUẺ",
    "hidden_spirits": "PHỤC THẦN / PHI THẦN",
    "time_influences": "THỜI LỆNH / NHẬT NGUYỆT",
    "legend": "Ký hiệu: ○ Lão dương",
}


class TextReportRendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.provider = SwissEphemerisCalendarProvider()
        cls.builder = ReadingBuilder()
        calendar = cls.provider.for_timestamp(REFERENCE_TIME)
        cls.reading = ReadingBuilder().build(
            Hexagram.from_values((7, 8, 7, 8, 7, 8)), calendar
        )

    def render(self, lines, sections=None, *, timestamp=REFERENCE_TIME):
        calendar = self.provider.for_timestamp(timestamp)
        reading = self.builder.build(Hexagram.from_values(lines), calendar)
        return TextReportRenderer().render(reading, sections)

    def test_renderer_accepts_native_config_object(self):
        sections = ReportSections.from_mapping({"header": False, "legend": False})
        report = TextReportRenderer().render(self.reading, sections)
        self.assertNotIn("KINH DỊCH — TAM TIỀN LỤC HÀO", report)
        self.assertNotIn("Ký hiệu:", report)
        self.assertIn("CAN CHI", report)

    def test_renderer_is_stateless_and_returns_complete_text(self):
        renderer = TextReportRenderer()
        text = renderer.render(self.reading)
        self.assertIn("KINH DỊCH — TAM TIỀN LỤC HÀO", text)
        self.assertIn("Không có hào động", text)
        self.assertTrue(text.endswith("\n"))
        self.assertFalse(hasattr(renderer, "_stream"))

    def test_report_groups_facts_and_rule_inferences(self):
        text = TextReportRenderer().render(self.reading)
        self.assertIn("[DỮ KIỆN TÍNH ĐƯỢC]", text)
        self.assertIn("[NHÃN SUY RA THEO QUY TẮC]", text)

    def test_casting_and_probability_sections_render_structured_data(self):
        values = (9, 7, 8, 6, 7, 8)
        coins = {
            6: (False, False, False),
            7: (True, False, False),
            8: (True, True, False),
            9: (True, True, True),
        }
        calendar = self.provider.for_timestamp(REFERENCE_TIME)
        reading = self.builder.build(Hexagram.from_values(values), calendar)
        report = ReadingReport(
            reading,
            tuple(CastLineResult(value, coins[value]) for value in values),
            casting_statistics(),
        )
        text = TextReportRenderer().render(
            report, {"casting_statistics": True}
        )
        self.assertIn("GIEO HÀO — SƠ → THƯỢNG", text)
        self.assertIn("THỐNG KÊ PHÉP GIEO BA ĐỒNG XU", text)
        self.assertIn("P(6 — Lão âm) = 1/8", text)
        self.assertIn("P(K=0) = 729/4096 (17.7978515625%)", text)
        self.assertIn("P(K≥1) = 3367/4096 (82.2021484375%)", text)
        self.assertIn("P(mỗi quẻ chủ) = 1/64 (1.5625%)", text)
        self.assertIn("chỉ phục vụ kiểm tra/audit", text)

    def test_report_prints_per_line_statuses_and_rules(self):
        report = self.render((7, 8, 7, 8, 7, 8))
        self.assertEqual(report.count("Nhật–Nguyệt:"), 6)
        self.assertIn("Vượng suy      : đồng hành=Vượng", report)
        self.assertIn("Nhật xung      : vượng/tướng hoặc được Nhật trợ", report)

    def test_report_lists_each_moving_line_and_its_labels(self):
        report = self.render((9, 7, 8, 6, 7, 8))
        section = report.split("QUAN HỆ HÀO ĐỘNG → HÀO BIẾN", 1)[1].split(
            "THỜI LỆNH / NHẬT NGUYỆT", 1
        )[0]
        self.assertIn("Hào 1 [9]", section)
        self.assertIn("Hào 4 [6]", section)
        self.assertNotIn("Hào 2 [", section)
        self.assertIn(" · ", section)

    def test_report_handles_no_moving_line_relations(self):
        report = self.render((7, 8, 7, 8, 7, 8))
        self.assertIn("Không có hào động để phân loại.", report)

    def test_moving_relation_section_can_be_disabled(self):
        report = self.render(
            (9, 7, 8, 6, 7, 8), {"moving_line_relations": False}
        )
        self.assertNotIn("QUAN HỆ HÀO ĐỘNG → HÀO BIẾN", report)

    def test_report_displays_branch_relations_and_three_harmony_state(self):
        report = self.render((6, 6, 6, 6, 6, 6))
        section = report.split("QUAN HỆ ĐỊA CHI TOÀN QUẺ", 1)[1].split(
            "PHỤC THẦN / PHI THẦN", 1
        )[0]
        self.assertIn("Quẻ Lục xung", section)
        self.assertIn("Lục xung", section)
        self.assertIn("Tam hình", section)
        self.assertIn("Kim [quẻ chủ]", section)
        self.assertIn("THÀNH CỤC", section)
        self.assertIn("không quét toàn cục theo policy mặc định", section)

    def test_report_displays_hidden_flying_relation_and_both_statuses(self):
        report = self.render((8, 8, 8, 8, 8, 7))
        section = report.split("PHỤC THẦN / PHI THẦN", 1)[1].split(
            "THỜI LỆNH / NHẬT NGUYỆT", 1
        )[0]
        self.assertIn("Lục thân vắng : Huynh đệ", section)
        self.assertIn("Phục Huynh đệ Nhâm Thân", section)
        self.assertIn("Phi Tử tôn Bính Tý", section)
        self.assertIn("Phục sinh Phi", section)
        self.assertIn("Trạng thái Phục:", section)
        self.assertIn("Trạng thái Phi :", section)

    def test_three_harmony_counts_distinct_active_branches(self):
        # Lines 1 and 6 both activate Mùi. Hợi and Mão are present but static.
        report = self.render((6, 6, 8, 7, 7, 6))
        wood = report.split("Mộc [quẻ chủ]", 1)[1].splitlines()[:2]
        self.assertIn("Hào 1 Mùi", wood[0])
        self.assertIn("Hào 6 Mùi", wood[0])
        self.assertIn("chưa thành cục", wood[1])
        self.assertIn("hai chi khác nhau", wood[1])

    def test_report_explains_when_no_hidden_spirit_is_needed(self):
        report = self.render((7, 7, 7, 7, 7, 7))
        self.assertIn("hiện đủ năm Lục thân; không đặt Phục thần", report)

    def test_report_displays_full_changed_metadata(self):
        report = self.render((9, 7, 7, 7, 7, 7))
        changed_section = report.split("QUẺ BIẾN —", 1)[1].split("HÀO ĐỘNG", 1)[0]
        self.assertIn("Thiên Phong Cấu (天風姤)", changed_section)
        self.assertIn("Quẻ số         : 44", changed_section)
        self.assertIn("Thượng quái    : Càn 乾", changed_section)
        self.assertIn("Hạ quái        : Tốn 巽", changed_section)
        self.assertIn("Cung           : Càn (Kim) — Nhất thế", changed_section)
        self.assertIn("Thế / Ứng      : Hào 1 / Hào 4", changed_section)

    def test_derived_hexagrams_are_an_explicit_report_mode(self):
        default_report = self.render((9, 7, 8, 6, 7, 8))
        self.assertNotIn("QUẺ DẪN XUẤT CẤU TRÚC", default_report)

        report = self.render(
            (9, 7, 8, 6, 7, 8), {"derived_hexagrams": True}
        )
        section = report.split("QUẺ DẪN XUẤT CẤU TRÚC", 1)[1].split(
            "HÀO ĐỘNG", 1
        )[0]
        self.assertIn("Quẻ hỗ:", section)
        self.assertIn("Quẻ tổng:", section)
        self.assertIn("Quẻ thác/sai:", section)
        self.assertIn("Hào 1:", section)
        self.assertIn("Hào 4:", section)
        self.assertIn("Hạ→Thượng:", section)
        self.assertNotIn("○ động", section)
        self.assertNotIn("× động", section)

    def test_report_has_changed_table_and_primary_reference_note(self):
        report = self.render((9, 9, 9, 9, 9, 9))
        changed_table = report.split(
            "LỤC HÀO QUẺ BIẾN — SƠ → THƯỢNG", 1
        )[1].split("ĐỐI CHIẾU HÀO CHỦ", 1)[0]
        self.assertIn("Ất Mùi", changed_table)
        self.assertIn("Quý Dậu", changed_table)
        self.assertIn("Phụ mẫu", changed_table)
        self.assertIn("Huynh đệ", changed_table)
        self.assertIn(
            "Lục thân quẻ biến được tính theo ngũ hành cung quẻ chủ: Kim.",
            changed_table,
        )

    def test_comparison_marks_only_actual_moving_lines(self):
        report = self.render((9, 7, 8, 6, 7, 8))
        comparison = report.split("ĐỐI CHIẾU HÀO CHỦ → HÀO BIẾN", 1)[1].split(
            "THỜI LỆNH / NHẬT NGUYỆT", 1
        )[0]
        self.assertEqual(comparison.count("★ ĐỘNG"), 2)
        self.assertEqual(comparison.count("· tĩnh"), 4)
        for number in range(1, 7):
            with self.subTest(hao=number):
                line = next(
                    text
                    for text in comparison.splitlines()
                    if text.strip().startswith(f"Hào {number} [")
                )
                self.assertIn(" → ", line)

    def test_report_defaults_to_every_top_level_section_enabled(self):
        report = self.render((9, 7, 8, 6, 7, 8))
        for section, marker in SECTION_MARKERS.items():
            with self.subTest(section=section):
                if section == "derived_hexagrams":
                    self.assertNotIn(marker, report)
                else:
                    self.assertIn(marker, report)

    def test_every_report_section_can_be_enabled_individually(self):
        all_disabled = {key: False for key in REPORT_SECTION_KEYS}
        for section, marker in SECTION_MARKERS.items():
            with self.subTest(section=section):
                report = self.render(
                    (9, 7, 8, 6, 7, 8), {**all_disabled, section: True}
                )
                self.assertIn(marker, report)
                self.assertTrue(report.startswith("\n"))

    def test_every_report_section_can_be_disabled_individually(self):
        all_enabled = {key: True for key in REPORT_SECTION_KEYS}
        for section, marker in SECTION_MARKERS.items():
            with self.subTest(section=section):
                report = self.render(
                    (9, 7, 8, 6, 7, 8), {**all_enabled, section: False}
                )
                self.assertNotIn(marker, report)

    def test_all_report_sections_disabled_produces_no_output(self):
        sections = {key: False for key in REPORT_SECTION_KEYS}
        self.assertEqual(self.render((9, 7, 8, 6, 7, 8), sections), "")

    def test_no_empty_facts_heading_for_a_reading_without_coin_history(self):
        sections = {key: key == "casting" for key in REPORT_SECTION_KEYS}
        self.assertEqual(TextReportRenderer().render(self.reading, sections), "")

    def test_primary_line_time_statuses_can_be_hidden_without_hiding_table(self):
        report = self.render(
            (9, 7, 8, 6, 7, 8), {"primary_line_time_statuses": False}
        )
        self.assertIn("LỤC HÀO QUẺ CHỦ — SƠ → THƯỢNG", report)
        self.assertNotIn("Nhật–Nguyệt:", report)

    def test_default_zi_boundary_is_visible_and_used_consistently(self):
        timestamp = datetime(
            2026, 8, 22, 23, 30, tzinfo=timezone(timedelta(hours=7))
        )
        calendar = self.provider.for_timestamp(timestamp)
        report = self.render((7, 8, 7, 8, 7, 8), timestamp=timestamp)
        expected_day = str(calendar.day)
        self.assertIn(f"Ngày Can Chi   : {expected_day}", report)
        self.assertIn(f"Nhật thần      : {expected_day}", report)
        self.assertIn("Đổi ngày lúc   : 23:00 (đầu giờ Tý)", report)


if __name__ == "__main__":
    unittest.main()
