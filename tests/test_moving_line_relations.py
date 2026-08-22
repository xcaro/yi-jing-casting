import io
import itertools
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone

from iching_data import (
    ADVANCING_BRANCH,
    BRANCH_ELEMENT,
    ELEMENT_ABSOLUTE_BRANCH,
    ELEMENT_TOMB_BRANCH,
    MOVING_LINE_RELATION_DEFINITIONS,
    PALACE_ELEMENT,
    RETREATING_BRANCH,
)
from report import print_report
from six_lines import (
    build_changed_table,
    build_moving_line_relations,
    build_table,
    classify_moving_line_relation,
    hexagram_info,
)


def row(branch, *, moving, hao=1, value=None):
    return {
        "hao": hao,
        "value": value if value is not None else (9 if moving else 8),
        "dong": moving,
        "branch": branch,
        "element": BRANCH_ELEMENT[branch],
    }


def classify(original, changed, *, month="Tý", empty=()):
    return classify_moving_line_relation(
        row(original, moving=True),
        row(changed, moving=False),
        month,
        frozenset(empty),
    )


class TransformationRuleTableTests(unittest.TestCase):
    def test_advancing_and_retreating_tables_are_explicit_inverses(self):
        self.assertEqual(ADVANCING_BRANCH, {
            "Hợi": "Tý", "Dần": "Mão", "Tỵ": "Ngọ", "Thân": "Dậu",
            "Sửu": "Thìn", "Thìn": "Mùi", "Mùi": "Tuất", "Tuất": "Sửu",
        })
        self.assertEqual(RETREATING_BRANCH, {
            "Tý": "Hợi", "Mão": "Dần", "Ngọ": "Tỵ", "Dậu": "Thân",
            "Thìn": "Sửu", "Mùi": "Thìn", "Tuất": "Mùi", "Sửu": "Tuất",
        })
        self.assertEqual(
            RETREATING_BRANCH,
            {changed: original for original, changed in ADVANCING_BRANCH.items()},
        )
        for original, changed in ADVANCING_BRANCH.items():
            with self.subTest(original=original, changed=changed):
                self.assertEqual(BRANCH_ELEMENT[original], BRANCH_ELEMENT[changed])

    def test_tomb_and_absolute_tables_include_water_earth_convention(self):
        self.assertEqual(ELEMENT_TOMB_BRANCH, {
            "Mộc": "Mùi", "Hỏa": "Tuất", "Thổ": "Thìn",
            "Kim": "Sửu", "Thủy": "Thìn",
        })
        self.assertEqual(ELEMENT_ABSOLUTE_BRANCH, {
            "Mộc": "Thân", "Hỏa": "Hợi", "Thổ": "Tỵ",
            "Kim": "Dần", "Thủy": "Tỵ",
        })

    def test_every_output_label_has_an_explicit_definition(self):
        expected = {
            "Hồi đầu sinh", "Hồi đầu khắc", "Hóa đồng hành",
            "Sinh xuất (hóa tiết khí)", "Khắc xuất", "Hóa tiến thần",
            "Hóa thoái thần", "Hóa hợp", "Hóa xung", "Hóa không",
            "Hóa phá", "Hóa mộ", "Hóa tuyệt", "Phục ngâm", "Phản ngâm",
        }
        self.assertEqual(set(MOVING_LINE_RELATION_DEFINITIONS), expected)
        self.assertTrue(all(MOVING_LINE_RELATION_DEFINITIONS.values()))


class MovingLineClassificationTests(unittest.TestCase):
    def test_all_five_element_directions(self):
        cases = [
            ("Tỵ", "Dần", "hoi_dau_sinh", "Hồi đầu sinh"),
            ("Dần", "Thân", "hoi_dau_khac", "Hồi đầu khắc"),
            ("Dần", "Mão", "hoa_dong_hanh", "Hóa đồng hành"),
            ("Dần", "Tỵ", "sinh_xuat", "Sinh xuất (hóa tiết khí)"),
            ("Dần", "Thìn", "khac_xuat", "Khắc xuất"),
        ]
        element_flags = {
            "hoi_dau_sinh", "hoi_dau_khac", "hoa_dong_hanh",
            "sinh_xuat", "khac_xuat",
        }
        for original, changed, expected_flag, expected_label in cases:
            result = classify(original, changed)
            with self.subTest(original=original, changed=changed):
                self.assertTrue(result[expected_flag])
                self.assertIn(expected_label, result["labels"])
                self.assertEqual(
                    [flag for flag in element_flags if result[flag]],
                    [expected_flag],
                )

    def test_all_advancing_and_retreating_pairs(self):
        for original, changed in ADVANCING_BRANCH.items():
            with self.subTest(kind="advance", original=original, changed=changed):
                self.assertTrue(classify(original, changed)["hoa_tien"])
        for original, changed in RETREATING_BRANCH.items():
            with self.subTest(kind="retreat", original=original, changed=changed):
                self.assertTrue(classify(original, changed)["hoa_thoai"])

    def test_combine_clash_fu_yin_and_fan_yin(self):
        combined = classify("Dần", "Hợi")
        clashed = classify("Dần", "Thân")
        repeated = classify("Dần", "Dần")

        self.assertTrue(combined["hoa_hop"])
        self.assertTrue(clashed["hoa_xung"])
        self.assertTrue(clashed["phan_ngam"])
        self.assertIn("Hóa xung", clashed["labels"])
        self.assertIn("Phản ngâm", clashed["labels"])
        self.assertTrue(repeated["phuc_ngam"])
        self.assertIn("Phục ngâm", repeated["labels"])

    def test_void_break_tomb_and_absolute(self):
        empty = classify("Dần", "Hợi", empty=("Hợi",))
        broken = classify("Dần", "Ngọ", month="Tý")
        tomb = classify("Dần", "Mùi")
        absolute = classify("Dần", "Thân")

        self.assertTrue(empty["hoa_khong"])
        self.assertTrue(broken["hoa_pha"])
        self.assertTrue(tomb["hoa_mo"])
        self.assertTrue(absolute["hoa_tuyet"])

    def test_only_actual_moving_lines_are_built(self):
        lines = [9, 7, 8, 6, 7, 8]
        primary_rows = build_table(lines, "Giáp", "Thủy")
        changed_rows = build_changed_table(lines, "Giáp")
        relations = build_moving_line_relations(
            primary_rows, changed_rows, "Giáp", "Tý", "Thân"
        )
        self.assertEqual([relation["hao"] for relation in relations], [1, 4])
        self.assertEqual([relation["value"] for relation in relations], [9, 6])

    def test_static_or_mismatched_rows_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "thực sự động"):
            classify_moving_line_relation(
                row("Dần", moving=False), row("Mão", moving=False), "Tý", ()
            )
        with self.assertRaisesRegex(ValueError, "cùng vị trí"):
            classify_moving_line_relation(
                row("Dần", moving=True, hao=1),
                row("Mão", moving=False, hao=2),
                "Tý",
                (),
            )

    def test_all_4096_possible_casts_produce_defined_labels(self):
        for lines in itertools.product((6, 7, 8, 9), repeat=6):
            primary_element = PALACE_ELEMENT[hexagram_info(lines)["palace"]]
            primary_rows = build_table(lines, "Giáp", primary_element)
            changed_rows = build_changed_table(lines, "Giáp")
            relations = build_moving_line_relations(
                primary_rows, changed_rows, "Giáp", "Tý", "Dần"
            )
            expected_moving = sum(value in (6, 9) for value in lines)

            self.assertEqual(len(relations), expected_moving)
            for relation in relations:
                self.assertTrue(relation["labels"])
                self.assertEqual(len(relation["labels"]), len(set(relation["labels"])))
                self.assertTrue(
                    set(relation["labels"]).issubset(MOVING_LINE_RELATION_DEFINITIONS)
                )


class MovingLineRelationReportTests(unittest.TestCase):
    def render(self, lines, sections=None):
        dt = datetime(2026, 8, 22, 12, tzinfo=timezone(timedelta(hours=7)))
        output = io.StringIO()
        with redirect_stdout(output):
            print_report(lines, dt, report_sections=sections)
        return output.getvalue()

    def test_report_lists_each_moving_line_and_its_labels(self):
        report = self.render([9, 7, 8, 6, 7, 8])
        section = report.split("QUAN HỆ HÀO ĐỘNG → HÀO BIẾN", 1)[1].split(
            "THỜI LỆNH / NHẬT NGUYỆT", 1
        )[0]
        self.assertIn("Hào 1 [9]", section)
        self.assertIn("Hào 4 [6]", section)
        self.assertNotIn("Hào 2 [", section)
        self.assertIn(" · ", section)

    def test_report_handles_no_moving_lines(self):
        report = self.render([7, 8, 7, 8, 7, 8])
        self.assertIn("Không có hào động để phân loại.", report)

    def test_relation_section_can_be_disabled(self):
        report = self.render(
            [9, 7, 8, 6, 7, 8], {"moving_line_relations": False}
        )
        self.assertNotIn("QUAN HỆ HÀO ĐỘNG → HÀO BIẾN", report)


if __name__ == "__main__":
    unittest.main()
