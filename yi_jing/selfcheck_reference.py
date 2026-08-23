"""Independent, reviewable reference data used only by the self-check.

This module deliberately does not import production rule tables.
"""

from __future__ import annotations


TRIGRAM_BITS = {
    "Khôn": 0b000,
    "Chấn": 0b001,
    "Khảm": 0b010,
    "Đoài": 0b011,
    "Cấn": 0b100,
    "Ly": 0b101,
    "Tốn": 0b110,
    "Càn": 0b111,
}

# King Wen number, upper, lower, Vietnamese name, Han name.
HEXAGRAMS = (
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
)

PALACE_SEQUENCES = {
    "Càn": ("乾為天", "天風姤", "天山遯", "天地否", "風地觀", "山地剝", "火地晉", "火天大有"),
    "Khảm": ("坎為水", "水澤節", "水雷屯", "水火既濟", "澤火革", "雷火豐", "地火明夷", "地水師"),
    "Cấn": ("艮為山", "山火賁", "山天大畜", "山澤損", "火澤睽", "天澤履", "風澤中孚", "風山漸"),
    "Chấn": ("震為雷", "雷地豫", "雷水解", "雷風恆", "地風升", "水風井", "澤風大過", "澤雷隨"),
    "Tốn": ("巽為風", "風天小畜", "風火家人", "風雷益", "天雷無妄", "火雷噬嗑", "山雷頤", "山風蠱"),
    "Ly": ("離為火", "火山旅", "火風鼎", "火水未濟", "山水蒙", "風水渙", "天水訟", "天火同人"),
    "Khôn": ("坤為地", "地雷復", "地澤臨", "地天泰", "雷天大壯", "澤天夬", "水天需", "水地比"),
    "Đoài": ("兌為澤", "澤水困", "澤地萃", "澤山咸", "水山蹇", "地山謙", "雷山小過", "雷澤歸妹"),
}

RANK_NAMES = ("Bản cung", "Nhất thế", "Nhị thế", "Tam thế", "Tứ thế", "Ngũ thế", "Du hồn", "Quy hồn")
SHI_YING = {1: (6, 3), 2: (1, 4), 3: (2, 5), 4: (3, 6), 5: (4, 1), 6: (5, 2), 7: (4, 1), 8: (3, 6)}
PALACE_ELEMENTS = {"Càn": "Kim", "Đoài": "Kim", "Ly": "Hỏa", "Chấn": "Mộc", "Tốn": "Mộc", "Khảm": "Thủy", "Cấn": "Thổ", "Khôn": "Thổ"}

NAJIA_BRANCHES = {
    "Càn": ("Tý", "Dần", "Thìn", "Ngọ", "Thân", "Tuất"),
    "Khảm": ("Dần", "Thìn", "Ngọ", "Thân", "Tuất", "Tý"),
    "Cấn": ("Thìn", "Ngọ", "Thân", "Tuất", "Tý", "Dần"),
    "Chấn": ("Tý", "Dần", "Thìn", "Ngọ", "Thân", "Tuất"),
    "Tốn": ("Sửu", "Hợi", "Dậu", "Mùi", "Tỵ", "Mão"),
    "Ly": ("Mão", "Sửu", "Hợi", "Dậu", "Mùi", "Tỵ"),
    "Khôn": ("Mùi", "Tỵ", "Mão", "Sửu", "Hợi", "Dậu"),
    "Đoài": ("Tỵ", "Mão", "Sửu", "Hợi", "Dậu", "Mùi"),
}
NAJIA_STEMS = {"Càn": ("Giáp", "Nhâm"), "Khảm": ("Mậu", "Mậu"), "Cấn": ("Bính", "Bính"), "Chấn": ("Canh", "Canh"), "Tốn": ("Tân", "Tân"), "Ly": ("Kỷ", "Kỷ"), "Khôn": ("Ất", "Quý"), "Đoài": ("Đinh", "Đinh")}
BRANCH_ELEMENT = {"Tý": "Thủy", "Sửu": "Thổ", "Dần": "Mộc", "Mão": "Mộc", "Thìn": "Thổ", "Tỵ": "Hỏa", "Ngọ": "Hỏa", "Mùi": "Thổ", "Thân": "Kim", "Dậu": "Kim", "Tuất": "Thổ", "Hợi": "Thủy"}
GENERATES = {"Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim", "Kim": "Thủy", "Thủy": "Mộc"}
CONTROLS = {"Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim", "Kim": "Mộc"}
CLASH = {"Tý": "Ngọ", "Ngọ": "Tý", "Sửu": "Mùi", "Mùi": "Sửu", "Dần": "Thân", "Thân": "Dần", "Mão": "Dậu", "Dậu": "Mão", "Thìn": "Tuất", "Tuất": "Thìn", "Tỵ": "Hợi", "Hợi": "Tỵ"}
COMBINE = {"Tý": "Sửu", "Sửu": "Tý", "Dần": "Hợi", "Hợi": "Dần", "Mão": "Tuất", "Tuất": "Mão", "Thìn": "Dậu", "Dậu": "Thìn", "Tỵ": "Thân", "Thân": "Tỵ", "Ngọ": "Mùi", "Mùi": "Ngọ"}
HARM = {"Tý": "Mùi", "Mùi": "Tý", "Sửu": "Ngọ", "Ngọ": "Sửu", "Dần": "Tỵ", "Tỵ": "Dần", "Mão": "Thìn", "Thìn": "Mão", "Thân": "Hợi", "Hợi": "Thân", "Dậu": "Tuất", "Tuất": "Dậu"}
BREAK = {"Tý": "Dậu", "Dậu": "Tý", "Sửu": "Thìn", "Thìn": "Sửu", "Dần": "Hợi", "Hợi": "Dần", "Mão": "Ngọ", "Ngọ": "Mão", "Tỵ": "Thân", "Thân": "Tỵ", "Mùi": "Tuất", "Tuất": "Mùi"}
PUNISHMENT_GROUPS = (
    frozenset(("Dần", "Tỵ", "Thân")),
    frozenset(("Sửu", "Tuất", "Mùi")),
    frozenset(("Tý", "Mão")),
)
SELF_PUNISHMENT = frozenset(("Thìn", "Ngọ", "Dậu", "Hợi"))
THREE_HARMONY = {
    "Thủy": ("Thân", "Tý", "Thìn"),
    "Kim": ("Tỵ", "Dậu", "Sửu"),
    "Hỏa": ("Dần", "Ngọ", "Tuất"),
    "Mộc": ("Hợi", "Mão", "Mùi"),
}
SIX_RELATIONS_ORDER = ("Phụ mẫu", "Huynh đệ", "Tử tôn", "Thê tài", "Quan quỷ")
ADVANCE = {"Hợi": "Tý", "Dần": "Mão", "Tỵ": "Ngọ", "Thân": "Dậu", "Sửu": "Thìn", "Thìn": "Mùi", "Mùi": "Tuất", "Tuất": "Sửu"}
RETREAT = {changed: original for original, changed in ADVANCE.items()}
TOMB = {"Mộc": "Mùi", "Hỏa": "Tuất", "Thổ": "Thìn", "Kim": "Sửu", "Thủy": "Thìn"}
ABSOLUTE = {"Mộc": "Thân", "Hỏa": "Hợi", "Thổ": "Tỵ", "Kim": "Dần", "Thủy": "Tỵ"}
SIX_GODS = ("Câu Trần", "Đằng Xà", "Bạch Hổ", "Huyền Vũ", "Thanh Long", "Chu Tước")
EMPTY_BRANCHES = frozenset(("Tuất", "Hợi"))  # Mậu Thìn day.
MONTH_BRANCH = "Thân"
DAY_BRANCH = "Thìn"


def metadata_by_bits() -> dict[int, dict]:
    result = {}
    placement = {
        name: (palace, rank)
        for palace, names in PALACE_SEQUENCES.items()
        for rank, name in enumerate(names, 1)
    }
    for number, upper, lower, name_vi, name_han in HEXAGRAMS:
        bits = TRIGRAM_BITS[lower] | (TRIGRAM_BITS[upper] << 3)
        palace, rank = placement[name_han]
        shi, ying = SHI_YING[rank]
        result[bits] = {
            "bits": bits,
            "name_vi": name_vi,
            "name_han": name_han,
            "king_wen": number,
            "upper": upper,
            "lower": lower,
            "palace": palace,
            "palace_element": PALACE_ELEMENTS[palace],
            "rank": rank,
            "rank_name": RANK_NAMES[rank - 1],
            "shi": shi,
            "ying": ying,
        }
    return result


METADATA_BY_BITS = metadata_by_bits()
