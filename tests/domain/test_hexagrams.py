import unittest

from yi_jing.domain.reference_data import (
    HEX_NAMES,
    KING_WEN,
    PALACE_MAP,
    TRIGRAM_BY_BITS,
    TRIGRAM_HAN,
    TRIGRAMS,
    king_wen_number,
)


EXPECTED_TRIGRAMS = {
    "Khôn": 0b000,
    "Chấn": 0b001,
    "Khảm": 0b010,
    "Đoài": 0b011,
    "Cấn": 0b100,
    "Ly": 0b101,
    "Tốn": 0b110,
    "Càn": 0b111,
}

EXPECTED_TRIGRAM_HAN = {
    "Càn": "乾",
    "Đoài": "兌",
    "Ly": "離",
    "Chấn": "震",
    "Tốn": "巽",
    "Khảm": "坎",
    "Cấn": "艮",
    "Khôn": "坤",
}

# King Wen number, upper trigram, lower trigram, Vietnamese name, Han name.
EXPECTED_HEXAGRAMS = [
    (1, "Càn", "Càn", "Càn vi Thiên", "乾為天"),
    (2, "Khôn", "Khôn", "Khôn vi Địa", "坤為地"),
    (3, "Khảm", "Chấn", "Thủy Lôi Truân", "水雷屯"),
    (4, "Cấn", "Khảm", "Sơn Thủy Mông", "山水蒙"),
    (5, "Khảm", "Càn", "Thủy Thiên Nhu", "水天需"),
    (6, "Càn", "Khảm", "Thiên Thủy Tụng", "天水訟"),
    (7, "Khôn", "Khảm", "Địa Thủy Sư", "地水師"),
    (8, "Khảm", "Khôn", "Thủy Địa Tỷ", "水地比"),
    (9, "Tốn", "Càn", "Phong Thiên Tiểu Súc", "風天小畜"),
    (10, "Càn", "Đoài", "Thiên Trạch Lý", "天澤履"),
    (11, "Khôn", "Càn", "Địa Thiên Thái", "地天泰"),
    (12, "Càn", "Khôn", "Thiên Địa Bĩ", "天地否"),
    (13, "Càn", "Ly", "Thiên Hỏa Đồng Nhân", "天火同人"),
    (14, "Ly", "Càn", "Hỏa Thiên Đại Hữu", "火天大有"),
    (15, "Khôn", "Cấn", "Địa Sơn Khiêm", "地山謙"),
    (16, "Chấn", "Khôn", "Lôi Địa Dự", "雷地豫"),
    (17, "Đoài", "Chấn", "Trạch Lôi Tùy", "澤雷隨"),
    (18, "Cấn", "Tốn", "Sơn Phong Cổ", "山風蠱"),
    (19, "Khôn", "Đoài", "Địa Trạch Lâm", "地澤臨"),
    (20, "Tốn", "Khôn", "Phong Địa Quan", "風地觀"),
    (21, "Ly", "Chấn", "Hỏa Lôi Phệ Hạp", "火雷噬嗑"),
    (22, "Cấn", "Ly", "Sơn Hỏa Bí", "山火賁"),
    (23, "Cấn", "Khôn", "Sơn Địa Bác", "山地剝"),
    (24, "Khôn", "Chấn", "Địa Lôi Phục", "地雷復"),
    (25, "Càn", "Chấn", "Thiên Lôi Vô Vọng", "天雷無妄"),
    (26, "Cấn", "Càn", "Sơn Thiên Đại Súc", "山天大畜"),
    (27, "Cấn", "Chấn", "Sơn Lôi Di", "山雷頤"),
    (28, "Đoài", "Tốn", "Trạch Phong Đại Quá", "澤風大過"),
    (29, "Khảm", "Khảm", "Khảm vi Thủy", "坎為水"),
    (30, "Ly", "Ly", "Ly vi Hỏa", "離為火"),
    (31, "Đoài", "Cấn", "Trạch Sơn Hàm", "澤山咸"),
    (32, "Chấn", "Tốn", "Lôi Phong Hằng", "雷風恆"),
    (33, "Càn", "Cấn", "Thiên Sơn Độn", "天山遯"),
    (34, "Chấn", "Càn", "Lôi Thiên Đại Tráng", "雷天大壯"),
    (35, "Ly", "Khôn", "Hỏa Địa Tấn", "火地晉"),
    (36, "Khôn", "Ly", "Địa Hỏa Minh Di", "地火明夷"),
    (37, "Tốn", "Ly", "Phong Hỏa Gia Nhân", "風火家人"),
    (38, "Ly", "Đoài", "Hỏa Trạch Khuê", "火澤睽"),
    (39, "Khảm", "Cấn", "Thủy Sơn Kiển", "水山蹇"),
    (40, "Chấn", "Khảm", "Lôi Thủy Giải", "雷水解"),
    (41, "Cấn", "Đoài", "Sơn Trạch Tổn", "山澤損"),
    (42, "Tốn", "Chấn", "Phong Lôi Ích", "風雷益"),
    (43, "Đoài", "Càn", "Trạch Thiên Quải", "澤天夬"),
    (44, "Càn", "Tốn", "Thiên Phong Cấu", "天風姤"),
    (45, "Đoài", "Khôn", "Trạch Địa Tụy", "澤地萃"),
    (46, "Khôn", "Tốn", "Địa Phong Thăng", "地風升"),
    (47, "Đoài", "Khảm", "Trạch Thủy Khốn", "澤水困"),
    (48, "Khảm", "Tốn", "Thủy Phong Tỉnh", "水風井"),
    (49, "Đoài", "Ly", "Trạch Hỏa Cách", "澤火革"),
    (50, "Ly", "Tốn", "Hỏa Phong Đỉnh", "火風鼎"),
    (51, "Chấn", "Chấn", "Chấn vi Lôi", "震為雷"),
    (52, "Cấn", "Cấn", "Cấn vi Sơn", "艮為山"),
    (53, "Tốn", "Cấn", "Phong Sơn Tiệm", "風山漸"),
    (54, "Chấn", "Đoài", "Lôi Trạch Quy Muội", "雷澤歸妹"),
    (55, "Chấn", "Ly", "Lôi Hỏa Phong", "雷火豐"),
    (56, "Ly", "Cấn", "Hỏa Sơn Lữ", "火山旅"),
    (57, "Tốn", "Tốn", "Tốn vi Phong", "巽為風"),
    (58, "Đoài", "Đoài", "Đoài vi Trạch", "兌為澤"),
    (59, "Tốn", "Khảm", "Phong Thủy Hoán", "風水渙"),
    (60, "Khảm", "Đoài", "Thủy Trạch Tiết", "水澤節"),
    (61, "Tốn", "Đoài", "Phong Trạch Trung Phu", "風澤中孚"),
    (62, "Chấn", "Cấn", "Lôi Sơn Tiểu Quá", "雷山小過"),
    (63, "Khảm", "Ly", "Thủy Hỏa Ký Tế", "水火既濟"),
    (64, "Ly", "Khảm", "Hỏa Thủy Vị Tế", "火水未濟"),
]


class TrigramTests(unittest.TestCase):
    def test_bit_masks_use_the_first_line_as_the_lowest_bit(self):
        self.assertEqual(TRIGRAMS, EXPECTED_TRIGRAMS)

    def test_reverse_bit_lookup_is_a_bijection(self):
        expected = {value: name for name, value in EXPECTED_TRIGRAMS.items()}
        self.assertEqual(TRIGRAM_BY_BITS, expected)

    def test_han_characters(self):
        self.assertEqual(TRIGRAM_HAN, EXPECTED_TRIGRAM_HAN)


class HexagramTests(unittest.TestCase):
    def test_all_64_upper_lower_combinations_are_present(self):
        expected_keys = {
            (upper, lower)
            for upper in EXPECTED_TRIGRAMS
            for lower in EXPECTED_TRIGRAMS
        }
        self.assertEqual(set(HEX_NAMES), expected_keys)

    def test_names_and_king_wen_numbers(self):
        self.assertEqual(len(EXPECTED_HEXAGRAMS), 64)
        for number, upper, lower, name_vi, name_han in EXPECTED_HEXAGRAMS:
            with self.subTest(number=number, name_han=name_han):
                self.assertEqual(HEX_NAMES[(upper, lower)], (name_vi, name_han))
                self.assertEqual(KING_WEN[name_han], number)
                self.assertEqual(king_wen_number(name_han), number)

    def test_palace_map_preserves_hexagram_metadata(self):
        for number, upper, lower, name_vi, name_han in EXPECTED_HEXAGRAMS:
            bits = TRIGRAMS[lower] | (TRIGRAMS[upper] << 3)
            info = PALACE_MAP[bits]
            with self.subTest(number=number, name_han=name_han):
                self.assertEqual(info["upper"], upper)
                self.assertEqual(info["lower"], lower)
                self.assertEqual(info["name_vi"], name_vi)
                self.assertEqual(info["name_han"], name_han)

    def test_king_wen_map_is_complete_and_unique(self):
        self.assertEqual(len(KING_WEN), 64)
        self.assertEqual(set(KING_WEN.values()), set(range(1, 65)))
        self.assertEqual(
            set(KING_WEN),
            {name_han for _name_vi, name_han in HEX_NAMES.values()},
        )

    def test_dia_loi_phuc_regression(self):
        self.assertEqual(HEX_NAMES[("Khôn", "Chấn")], ("Địa Lôi Phục", "地雷復"))
        self.assertEqual(king_wen_number("地雷復"), 24)
        self.assertEqual(HEX_NAMES[("Chấn", "Khôn")], ("Lôi Địa Dự", "雷地豫"))
        self.assertEqual(king_wen_number("雷地豫"), 16)

    def test_unknown_king_wen_name_returns_question_mark(self):
        self.assertEqual(king_wen_number("không tồn tại"), "?")


if __name__ == "__main__":
    unittest.main()
