import unittest

from yi_jing.domain.models import Hexagram
from yi_jing.domain.reference_data import (
    BRANCH_ELEMENT,
    NAJIA_BRANCHES,
)
from yi_jing.domain.rules import build_rows, metadata_for, six_relations


def changed_rows_for(lines, day_stem="Giáp"):
    primary = Hexagram.from_values(lines)
    return build_rows(
        primary.transformed(), day_stem, metadata_for(primary).palace_element
    )


class ChangedHexagramTableTests(unittest.TestCase):
    def test_old_yin_and_old_yang_transform_to_stable_opposites(self):
        self.assertEqual(
            Hexagram.from_values([6, 7, 8, 9, 6, 9]).transformed().values,
            (7, 7, 8, 8, 7, 8),
        )

    def test_changed_table_contains_full_najia_and_changed_shi_ying(self):
        # Six old-yang lines transform pure Càn into pure Khôn.
        rows = changed_rows_for([9, 9, 9, 9, 9, 9])

        self.assertEqual([int(row.value) for row in rows], [8] * 6)
        self.assertEqual(
            [row.branch for row in rows],
            ["Mùi", "Tỵ", "Mão", "Sửu", "Hợi", "Dậu"],
        )
        self.assertEqual(
            [row.stem for row in rows],
            ["Ất", "Ất", "Ất", "Quý", "Quý", "Quý"],
        )
        self.assertEqual(
            [row.element for row in rows],
            ["Thổ", "Hỏa", "Mộc", "Thổ", "Thủy", "Kim"],
        )
        self.assertEqual([row.role for row in rows], ["", "", "Ứng", "", "", "Thế"])
        self.assertTrue(all(not row.is_moving for row in rows))

    def test_changed_relations_use_primary_palace_element(self):
        # Primary Càn belongs to Metal, while changed Khôn belongs to Earth.
        primary = [9, 9, 9, 9, 9, 9]
        hexagram = Hexagram.from_values(primary)
        self.assertEqual(metadata_for(hexagram).palace, "Càn")
        self.assertEqual(metadata_for(hexagram.transformed()).palace, "Khôn")

        rows = changed_rows_for(primary)
        self.assertEqual(
            [row.six_relation for row in rows],
            ["Phụ mẫu", "Quan quỷ", "Thê tài", "Phụ mẫu", "Tử tôn", "Huynh đệ"],
        )

    def test_changed_shi_ying_follow_changed_hexagram_rank(self):
        # Càn (Bản cung, Thế 6/Ứng 3) → Thiên Phong Cấu
        # (Nhất thế, Thế 1/Ứng 4).
        rows = changed_rows_for([9, 7, 7, 7, 7, 7])
        self.assertEqual([row.role for row in rows], ["Thế", "", "", "Ứng", "", ""])

    def test_changed_table_for_all_primary_and_changed_hexagrams(self):
        # Make every line moving. The 64 primary patterns then transform into
        # all 64 complementary changed patterns while preserving every
        # possible primary-palace reference for Lục thân.
        for bits in range(64):
            primary = [9 if bits & (1 << index) else 6 for index in range(6)]
            hexagram = Hexagram.from_values(primary)
            primary_info = metadata_for(hexagram)
            changed_info = metadata_for(hexagram.transformed())
            rows = changed_rows_for(primary)
            expected_branches = (
                NAJIA_BRANCHES[changed_info.lower][:3]
                + NAJIA_BRANCHES[changed_info.upper][3:]
            )
            reference_element = primary_info.palace_element

            with self.subTest(primary=primary_info.name_han, changed=changed_info.name_han):
                self.assertEqual([row.branch for row in rows], expected_branches)
                self.assertEqual(
                    [row.six_relation for row in rows],
                    [
                        six_relations(reference_element, BRANCH_ELEMENT[branch])
                        for branch in expected_branches
                    ],
                )
                self.assertEqual(rows[changed_info.shi - 1].role, "Thế")
                self.assertEqual(rows[changed_info.ying - 1].role, "Ứng")


if __name__ == "__main__":
    unittest.main()
