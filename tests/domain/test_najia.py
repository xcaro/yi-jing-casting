import unittest

from yi_jing.domain.reference_data import (
    BRANCH_ELEMENT,
    NAJIA_BRANCHES,
    NAJIA_STEMS,
    PALACE_ELEMENT,
    PALACE_MAP,
)
from yi_jing.domain.models import Hexagram
from yi_jing.domain.rules import build_rows


EXPECTED_NAJIA_BRANCHES = {
    "Càn": ["Tý", "Dần", "Thìn", "Ngọ", "Thân", "Tuất"],
    "Khảm": ["Dần", "Thìn", "Ngọ", "Thân", "Tuất", "Tý"],
    "Cấn": ["Thìn", "Ngọ", "Thân", "Tuất", "Tý", "Dần"],
    "Chấn": ["Tý", "Dần", "Thìn", "Ngọ", "Thân", "Tuất"],
    "Tốn": ["Sửu", "Hợi", "Dậu", "Mùi", "Tỵ", "Mão"],
    "Ly": ["Mão", "Sửu", "Hợi", "Dậu", "Mùi", "Tỵ"],
    "Khôn": ["Mùi", "Tỵ", "Mão", "Sửu", "Hợi", "Dậu"],
    "Đoài": ["Tỵ", "Mão", "Sửu", "Hợi", "Dậu", "Mùi"],
}

EXPECTED_NAJIA_STEMS = {
    "Càn": ("Giáp", "Nhâm"),
    "Khảm": ("Mậu", "Mậu"),
    "Cấn": ("Bính", "Bính"),
    "Chấn": ("Canh", "Canh"),
    "Tốn": ("Tân", "Tân"),
    "Ly": ("Kỷ", "Kỷ"),
    "Khôn": ("Ất", "Quý"),
    "Đoài": ("Đinh", "Đinh"),
}


def stable_lines_from_bits(bits):
    """Convert a six-bit hexagram to non-moving line values, first line first."""
    return [7 if bits & (1 << index) else 8 for index in range(6)]


class NajiaDataTests(unittest.TestCase):
    def test_najia_branch_tables(self):
        self.assertEqual(NAJIA_BRANCHES, EXPECTED_NAJIA_BRANCHES)

    def test_najia_stem_tables(self):
        self.assertEqual(NAJIA_STEMS, EXPECTED_NAJIA_STEMS)

    def test_build_table_najia_for_all_64_hexagrams(self):
        for bits, info in PALACE_MAP.items():
            lines = stable_lines_from_bits(bits)
            rows = build_rows(
                Hexagram.from_values(lines),
                "Giáp",
                PALACE_ELEMENT[info["palace"]],
            )

            expected_branches = (
                EXPECTED_NAJIA_BRANCHES[info["lower"]][:3]
                + EXPECTED_NAJIA_BRANCHES[info["upper"]][3:]
            )
            lower_stem, _ = EXPECTED_NAJIA_STEMS[info["lower"]]
            _, upper_stem = EXPECTED_NAJIA_STEMS[info["upper"]]
            expected_stems = [lower_stem] * 3 + [upper_stem] * 3

            with self.subTest(name=info["name_han"]):
                self.assertEqual([row.branch for row in rows], expected_branches)
                self.assertEqual([row.stem for row in rows], expected_stems)
                self.assertEqual(
                    [row.element for row in rows],
                    [BRANCH_ELEMENT[branch] for branch in expected_branches],
                )
                self.assertEqual([row.position for row in rows], list(range(1, 7)))
                self.assertTrue(all(not row.is_moving for row in rows))

    def test_son_dia_bac_upper_gen_starts_with_tuat(self):
        info = next(info for info in PALACE_MAP.values() if info["name_han"] == "山地剝")
        bits = next(bits for bits, value in PALACE_MAP.items() if value is info)
        rows = build_rows(
            Hexagram.from_values(stable_lines_from_bits(bits)),
            "Giáp",
            PALACE_ELEMENT[info["palace"]],
        )
        self.assertEqual([row.branch for row in rows], [
            "Mùi", "Tỵ", "Mão", "Tuất", "Tý", "Dần",
        ])


if __name__ == "__main__":
    unittest.main()
