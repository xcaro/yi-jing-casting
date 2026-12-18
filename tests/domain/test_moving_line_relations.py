import itertools
import unittest

from yi_jing.domain.models import Hexagram, SixLineRow
from yi_jing.domain.reference_data import (
    ADVANCING_BRANCH,
    BRANCH_ELEMENT,
    BRANCH_INDEX,
    ELEMENT_ABSOLUTE_BRANCH,
    ELEMENT_TOMB_BRANCH,
    MOVING_LINE_RELATION_DEFINITIONS,
    RETREATING_BRANCH,
)
from yi_jing.domain.rules import (
    build_rows,
    classify_moving_line_relation,
    metadata_for,
    void_branches,
)


def row(branch, *, moving, hao=1, value=None):
    return SixLineRow(
        position=hao,
        value=value if value is not None else (9 if moving else 8),
        branch=branch,
        stem="Giáp" if BRANCH_INDEX[branch] % 2 == 0 else "Ất",
        element=BRANCH_ELEMENT[branch],
        six_relation="",
        role="",
        god="",
    )


def classify(original, changed, *, month="Tý", empty=()):
    return classify_moving_line_relation(
        row(original, moving=True),
        row(changed, moving=False),
        month,
        frozenset(empty),
    )


def rows_for(lines, day_stem="Giáp"):
    primary = Hexagram.from_values(lines)
    reference_element = metadata_for(primary).palace_element
    return (
        build_rows(primary, day_stem, reference_element),
        build_rows(primary.transformed(), day_stem, reference_element),
    )


def relations_for(lines, day_stem="Giáp", day_branch="Tý", month_branch="Thân"):
    primary_rows, changed_rows = rows_for(lines, day_stem)
    empty = frozenset(void_branches(day_stem, day_branch))
    return tuple(
        classify_moving_line_relation(primary, changed, month_branch, empty)
        for primary, changed in zip(primary_rows, changed_rows)
        if primary.is_moving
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
                self.assertTrue(getattr(result, expected_flag))
                self.assertIn(expected_label, result.labels)
                self.assertEqual(
                    [flag for flag in element_flags if getattr(result, flag)],
                    [expected_flag],
                )

    def test_all_advancing_and_retreating_pairs(self):
        for original, changed in ADVANCING_BRANCH.items():
            with self.subTest(kind="advance", original=original, changed=changed):
                self.assertTrue(classify(original, changed).hoa_tien)
        for original, changed in RETREATING_BRANCH.items():
            with self.subTest(kind="retreat", original=original, changed=changed):
                self.assertTrue(classify(original, changed).hoa_thoai)

    def test_combine_clash_fu_yin_and_fan_yin(self):
        combined = classify("Dần", "Hợi")
        clashed = classify("Dần", "Thân")
        repeated = classify("Dần", "Dần")

        self.assertTrue(combined.hoa_hop)
        self.assertTrue(clashed.hoa_xung)
        self.assertTrue(clashed.phan_ngam)
        self.assertIn("Hóa xung", clashed.labels)
        self.assertIn("Phản ngâm", clashed.labels)
        self.assertTrue(repeated.phuc_ngam)
        self.assertIn("Phục ngâm", repeated.labels)

    def test_void_break_tomb_and_absolute(self):
        empty = classify("Dần", "Hợi", empty=("Hợi",))
        broken = classify("Dần", "Ngọ", month="Tý")
        tomb = classify("Dần", "Mùi")
        absolute = classify("Dần", "Thân")

        self.assertTrue(empty.hoa_khong)
        self.assertTrue(broken.hoa_pha)
        self.assertTrue(tomb.hoa_mo)
        self.assertTrue(absolute.hoa_tuyet)

    def test_only_actual_moving_lines_are_built(self):
        lines = [9, 7, 8, 6, 7, 8]
        relations = relations_for(lines)
        self.assertEqual([relation.position for relation in relations], [1, 4])
        self.assertEqual([int(relation.value) for relation in relations], [9, 6])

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
        for original, changed in ((9, 7), (6, 8), (6, 9), (9, 6)):
            with self.subTest(original=original, changed=changed), self.assertRaises(ValueError):
                classify_moving_line_relation(
                    row("Dần", moving=True, value=original),
                    row("Mão", moving=False, value=changed),
                    "Tý",
                    (),
                )

    def test_all_4096_possible_casts_produce_defined_labels(self):
        for lines in itertools.product((6, 7, 8, 9), repeat=6):
            relations = relations_for(lines, month_branch="Dần")
            expected_moving = sum(value in (6, 9) for value in lines)

            self.assertEqual(len(relations), expected_moving)
            for relation in relations:
                self.assertTrue(relation.labels)
                self.assertEqual(len(relation.labels), len(set(relation.labels)))
                self.assertTrue(
                    set(relation.labels).issubset(MOVING_LINE_RELATION_DEFINITIONS)
                )


if __name__ == "__main__":
    unittest.main()
