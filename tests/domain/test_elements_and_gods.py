import unittest

from yi_jing.domain.models import StemBranch
from yi_jing.domain.reference_data import (
    BRANCH_ELEMENT,
    BRANCH_INDEX,
    BRANCHES,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    PALACE_ELEMENT,
    SIX_GODS_BY_STEM,
    SIX_GODS_ORDER,
    STEMS,
)
from yi_jing.domain.rules import six_gods, six_relations, void_branches


class StemBranchTests(unittest.TestCase):
    def test_stem_order(self):
        self.assertEqual(
            STEMS,
            ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"],
        )

    def test_branch_order_and_indexes(self):
        expected = [
            "Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ",
            "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi",
        ]
        self.assertEqual(BRANCHES, expected)
        self.assertEqual(BRANCH_INDEX, {branch: index for index, branch in enumerate(expected)})

    def test_branch_elements(self):
        self.assertEqual(BRANCH_ELEMENT, {
            "Tý": "Thủy", "Sửu": "Thổ", "Dần": "Mộc", "Mão": "Mộc",
            "Thìn": "Thổ", "Tỵ": "Hỏa", "Ngọ": "Hỏa", "Mùi": "Thổ",
            "Thân": "Kim", "Dậu": "Kim", "Tuất": "Thổ", "Hợi": "Thủy",
        })

    def test_six_xun_void_pairs(self):
        expected = {
            ("Giáp", "Tý"): ("Tuất", "Hợi"),
            ("Giáp", "Tuất"): ("Thân", "Dậu"),
            ("Giáp", "Thân"): ("Ngọ", "Mùi"),
            ("Giáp", "Ngọ"): ("Thìn", "Tỵ"),
            ("Giáp", "Thìn"): ("Dần", "Mão"),
            ("Giáp", "Dần"): ("Tý", "Sửu"),
        }
        for day, branches in expected.items():
            with self.subTest(day=day):
                self.assertEqual(void_branches(*day), branches)

    def test_only_the_60_cyclic_pairs_have_void_branches(self):
        void_pairs = (
            ("Tuất", "Hợi"), ("Thân", "Dậu"), ("Ngọ", "Mùi"),
            ("Thìn", "Tỵ"), ("Dần", "Mão"), ("Tý", "Sửu"),
        )
        valid = {
            (STEMS[i % 10], BRANCHES[i % 12]): void_pairs[i // 10]
            for i in range(60)
        }
        for stem in STEMS:
            for branch in BRANCHES:
                pair = (stem, branch)
                with self.subTest(pair=pair):
                    if pair in valid:
                        self.assertEqual(str(StemBranch(*pair)), " ".join(pair))
                        self.assertEqual(void_branches(*pair), valid[pair])
                    else:
                        with self.assertRaises(ValueError):
                            StemBranch(*pair)
                        with self.assertRaises(ValueError):
                            void_branches(*pair)


class ElementTests(unittest.TestCase):
    def test_palace_elements(self):
        self.assertEqual(PALACE_ELEMENT, {
            "Càn": "Kim", "Đoài": "Kim", "Ly": "Hỏa", "Chấn": "Mộc",
            "Tốn": "Mộc", "Khảm": "Thủy", "Cấn": "Thổ", "Khôn": "Thổ",
        })

    def test_generation_cycle(self):
        self.assertEqual(ELEMENT_GENERATES, {
            "Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim",
            "Kim": "Thủy", "Thủy": "Mộc",
        })

    def test_control_cycle(self):
        self.assertEqual(ELEMENT_CONTROLS, {
            "Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa",
            "Hỏa": "Kim", "Kim": "Mộc",
        })

    def test_all_five_six_relations_for_each_palace_element(self):
        for palace_element in ELEMENT_GENERATES:
            expected = {
                palace_element: "Huynh đệ",
                ELEMENT_GENERATES[palace_element]: "Tử tôn",
                next(e for e, generated in ELEMENT_GENERATES.items() if generated == palace_element): "Phụ mẫu",
                ELEMENT_CONTROLS[palace_element]: "Thê tài",
                next(e for e, controlled in ELEMENT_CONTROLS.items() if controlled == palace_element): "Quan quỷ",
            }
            for line_element, relation in expected.items():
                with self.subTest(palace=palace_element, line=line_element):
                    self.assertEqual(six_relations(palace_element, line_element), relation)


class SixGodTests(unittest.TestCase):
    def test_six_god_data(self):
        self.assertEqual(SIX_GODS_ORDER, [
            "Thanh Long", "Chu Tước", "Câu Trần",
            "Đằng Xà", "Bạch Hổ", "Huyền Vũ",
        ])
        self.assertEqual(SIX_GODS_BY_STEM, {
            "Giáp": "Thanh Long", "Ất": "Thanh Long",
            "Bính": "Chu Tước", "Đinh": "Chu Tước",
            "Mậu": "Câu Trần", "Kỷ": "Đằng Xà",
            "Canh": "Bạch Hổ", "Tân": "Bạch Hổ",
            "Nhâm": "Huyền Vũ", "Quý": "Huyền Vũ",
        })

    def test_six_gods_rotate_from_the_day_stem(self):
        for stem, first_god in SIX_GODS_BY_STEM.items():
            start = SIX_GODS_ORDER.index(first_god)
            expected = tuple(SIX_GODS_ORDER[(start + index) % 6] for index in range(6))
            with self.subTest(stem=stem):
                self.assertEqual(six_gods(stem), expected)


if __name__ == "__main__":
    unittest.main()
