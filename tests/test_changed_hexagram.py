import io
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone

from iching_data import BRANCH_ELEMENT, NAJIA_BRANCHES, PALACE_ELEMENT
from report import print_report
from six_lines import (
    build_changed_table,
    hexagram_info,
    palace_world_to_shiying,
    six_relations,
    transformed_lines,
)


class ChangedHexagramTableTests(unittest.TestCase):
    def test_old_yin_and_old_yang_transform_to_stable_opposites(self):
        self.assertEqual(
            transformed_lines([6, 7, 8, 9, 6, 9]),
            [7, 7, 8, 8, 7, 8],
        )

    def test_changed_table_contains_full_najia_and_changed_shi_ying(self):
        # Six old-yang lines transform pure Càn into pure Khôn.
        rows = build_changed_table([9, 9, 9, 9, 9, 9], "Giáp")

        self.assertEqual([row["value"] for row in rows], [8] * 6)
        self.assertEqual(
            [row["branch"] for row in rows],
            ["Mùi", "Tỵ", "Mão", "Sửu", "Hợi", "Dậu"],
        )
        self.assertEqual(
            [row["stem"] for row in rows],
            ["Ất", "Ất", "Ất", "Quý", "Quý", "Quý"],
        )
        self.assertEqual(
            [row["element"] for row in rows],
            ["Thổ", "Hỏa", "Mộc", "Thổ", "Thủy", "Kim"],
        )
        self.assertEqual([row["than"] for row in rows], ["", "", "Ứng", "", "", "Thế"])
        self.assertTrue(all(not row["dong"] for row in rows))

    def test_changed_relations_use_primary_palace_element(self):
        # Primary Càn belongs to Metal, while changed Khôn belongs to Earth.
        primary = [9, 9, 9, 9, 9, 9]
        changed = transformed_lines(primary)
        self.assertEqual(hexagram_info(primary)["palace"], "Càn")
        self.assertEqual(hexagram_info(changed)["palace"], "Khôn")

        rows = build_changed_table(primary, "Giáp")
        self.assertEqual(
            [row["luc_than"] for row in rows],
            ["Phụ mẫu", "Quan quỷ", "Thê tài", "Phụ mẫu", "Tử tôn", "Huynh đệ"],
        )

    def test_changed_shi_ying_follow_changed_hexagram_rank(self):
        # Càn (Bản cung, Thế 6/Ứng 3) → Thiên Phong Cấu
        # (Nhất thế, Thế 1/Ứng 4).
        rows = build_changed_table([9, 7, 7, 7, 7, 7], "Giáp")
        self.assertEqual([row["than"] for row in rows], ["Thế", "", "", "Ứng", "", ""])

    def test_changed_table_for_all_primary_and_changed_hexagrams(self):
        # Make every line moving. The 64 primary patterns then transform into
        # all 64 complementary changed patterns while preserving every
        # possible primary-palace reference for Lục thân.
        for bits in range(64):
            primary = [9 if bits & (1 << index) else 6 for index in range(6)]
            primary_info = hexagram_info(primary)
            changed_info = hexagram_info(transformed_lines(primary))
            rows = build_changed_table(primary, "Giáp")
            expected_branches = (
                NAJIA_BRANCHES[changed_info["lower"]][:3]
                + NAJIA_BRANCHES[changed_info["upper"]][3:]
            )
            reference_element = PALACE_ELEMENT[primary_info["palace"]]
            shi, ying = palace_world_to_shiying(changed_info["rank"])

            with self.subTest(primary=primary_info["name_han"], changed=changed_info["name_han"]):
                self.assertEqual([row["branch"] for row in rows], expected_branches)
                self.assertEqual(
                    [row["luc_than"] for row in rows],
                    [
                        six_relations(reference_element, BRANCH_ELEMENT[branch])
                        for branch in expected_branches
                    ],
                )
                self.assertEqual(rows[shi - 1]["than"], "Thế")
                self.assertEqual(rows[ying - 1]["than"], "Ứng")


class ChangedHexagramReportTests(unittest.TestCase):
    def render(self, lines):
        dt = datetime(2026, 8, 22, 12, tzinfo=timezone(timedelta(hours=7)))
        output = io.StringIO()
        with redirect_stdout(output):
            print_report(lines, dt)
        return output.getvalue()

    def test_report_displays_full_changed_metadata(self):
        report = self.render([9, 7, 7, 7, 7, 7])
        changed_section = report.split("QUẺ BIẾN —", 1)[1].split("HÀO ĐỘNG", 1)[0]

        self.assertIn("Thiên Phong Cấu (天風姤)", changed_section)
        self.assertIn("Quẻ số         : 44", changed_section)
        self.assertIn("Thượng quái    : Càn 乾", changed_section)
        self.assertIn("Hạ quái        : Tốn 巽", changed_section)
        self.assertIn("Cung           : Càn (Kim) — Nhất thế", changed_section)
        self.assertIn("Thế / Ứng      : Hào 1 / Hào 4", changed_section)

    def test_report_has_changed_table_and_primary_reference_note(self):
        report = self.render([9, 9, 9, 9, 9, 9])
        changed_table = report.split(
            "LỤC HÀO QUẺ BIẾN — SƠ → THƯỢNG", 1
        )[1].split("ĐỐI CHIẾU HÀO CHỦ", 1)[0]

        self.assertIn("Ất Mùi", changed_table)
        self.assertIn("Quý Dậu", changed_table)
        self.assertIn("Phụ mẫu", changed_table)
        self.assertIn("Huynh đệ", changed_table)
        self.assertIn("Lục thân quẻ biến được tính theo ngũ hành cung quẻ chủ: Kim.", changed_table)

    def test_comparison_marks_only_actual_moving_lines(self):
        report = self.render([9, 7, 8, 6, 7, 8])
        comparison = report.split("ĐỐI CHIẾU HÀO CHỦ → HÀO BIẾN", 1)[1].split(
            "THỜI LỆNH / NHẬT NGUYỆT", 1
        )[0]

        self.assertEqual(comparison.count("★ ĐỘNG"), 2)
        self.assertEqual(comparison.count("· tĩnh"), 4)
        for number in range(1, 7):
            with self.subTest(hao=number):
                line = next(
                    text for text in comparison.splitlines()
                    if text.strip().startswith(f"Hào {number} [")
                )
                self.assertIn(" → ", line)


if __name__ == "__main__":
    unittest.main()
