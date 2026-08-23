"""Dữ liệu tĩnh"""

TRIGRAMS = {
    "Khảm": 2, "Khôn": 0, "Chấn": 1, "Tốn": 6,
    "Càn": 7, "Đoài": 3, "Cấn": 4, "Ly": 5,
}
TRIGRAM_BY_BITS = {value: name for name, value in TRIGRAMS.items()}
TRIGRAM_HAN = {
    "Càn": "乾", "Đoài": "兌", "Ly": "離", "Chấn": "震",
    "Tốn": "巽", "Khảm": "坎", "Cấn": "艮", "Khôn": "坤",
}

HEX_NAMES = {
    ("Càn", "Càn"): ("Càn vi Thiên", "乾為天"), ("Càn", "Đoài"): ("Thiên Trạch Lý", "天澤履"), ("Càn", "Ly"): ("Thiên Hỏa Đồng Nhân", "天火同人"), ("Càn", "Chấn"): ("Thiên Lôi Vô Vọng", "天雷無妄"), ("Càn", "Tốn"): ("Thiên Phong Cấu", "天風姤"), ("Càn", "Khảm"): ("Thiên Thủy Tụng", "天水訟"), ("Càn", "Cấn"): ("Thiên Sơn Độn", "天山遯"), ("Càn", "Khôn"): ("Thiên Địa Bĩ", "天地否"),
    ("Đoài", "Càn"): ("Trạch Thiên Quải", "澤天夬"), ("Đoài", "Đoài"): ("Đoài vi Trạch", "兌為澤"), ("Đoài", "Ly"): ("Trạch Hỏa Cách", "澤火革"), ("Đoài", "Chấn"): ("Trạch Lôi Tùy", "澤雷隨"), ("Đoài", "Tốn"): ("Trạch Phong Đại Quá", "澤風大過"), ("Đoài", "Khảm"): ("Trạch Thủy Khốn", "澤水困"), ("Đoài", "Cấn"): ("Trạch Sơn Hàm", "澤山咸"), ("Đoài", "Khôn"): ("Trạch Địa Tụy", "澤地萃"),
    ("Ly", "Càn"): ("Hỏa Thiên Đại Hữu", "火天大有"), ("Ly", "Đoài"): ("Hỏa Trạch Khuê", "火澤睽"), ("Ly", "Ly"): ("Ly vi Hỏa", "離為火"), ("Ly", "Chấn"): ("Hỏa Lôi Phệ Hạp", "火雷噬嗑"), ("Ly", "Tốn"): ("Hỏa Phong Đỉnh", "火風鼎"), ("Ly", "Khảm"): ("Hỏa Thủy Vị Tế", "火水未濟"), ("Ly", "Cấn"): ("Hỏa Sơn Lữ", "火山旅"), ("Ly", "Khôn"): ("Hỏa Địa Tấn", "火地晉"),
    ("Chấn", "Càn"): ("Lôi Thiên Đại Tráng", "雷天大壯"), ("Chấn", "Đoài"): ("Lôi Trạch Quy Muội", "雷澤歸妹"), ("Chấn", "Ly"): ("Lôi Hỏa Phong", "雷火豐"), ("Chấn", "Chấn"): ("Chấn vi Lôi", "震為雷"), ("Chấn", "Tốn"): ("Lôi Phong Hằng", "雷風恆"), ("Chấn", "Khảm"): ("Lôi Thủy Giải", "雷水解"), ("Chấn", "Cấn"): ("Lôi Sơn Tiểu Quá", "雷山小過"), ("Chấn", "Khôn"): ("Lôi Địa Dự", "雷地豫"),
    ("Tốn", "Càn"): ("Phong Thiên Tiểu Súc", "風天小畜"), ("Tốn", "Đoài"): ("Phong Trạch Trung Phu", "風澤中孚"), ("Tốn", "Ly"): ("Phong Hỏa Gia Nhân", "風火家人"), ("Tốn", "Chấn"): ("Phong Lôi Ích", "風雷益"), ("Tốn", "Tốn"): ("Tốn vi Phong", "巽為風"), ("Tốn", "Khảm"): ("Phong Thủy Hoán", "風水渙"), ("Tốn", "Cấn"): ("Phong Sơn Tiệm", "風山漸"), ("Tốn", "Khôn"): ("Phong Địa Quan", "風地觀"),
    ("Khảm", "Càn"): ("Thủy Thiên Nhu", "水天需"), ("Khảm", "Đoài"): ("Thủy Trạch Tiết", "水澤節"), ("Khảm", "Ly"): ("Thủy Hỏa Ký Tế", "水火既濟"), ("Khảm", "Chấn"): ("Thủy Lôi Truân", "水雷屯"), ("Khảm", "Tốn"): ("Thủy Phong Tỉnh", "水風井"), ("Khảm", "Khảm"): ("Khảm vi Thủy", "坎為水"), ("Khảm", "Cấn"): ("Thủy Sơn Kiển", "水山蹇"), ("Khảm", "Khôn"): ("Thủy Địa Tỷ", "水地比"),
    ("Cấn", "Càn"): ("Sơn Thiên Đại Súc", "山天大畜"), ("Cấn", "Đoài"): ("Sơn Trạch Tổn", "山澤損"), ("Cấn", "Ly"): ("Sơn Hỏa Bí", "山火賁"), ("Cấn", "Chấn"): ("Sơn Lôi Di", "山雷頤"), ("Cấn", "Tốn"): ("Sơn Phong Cổ", "山風蠱"), ("Cấn", "Khảm"): ("Sơn Thủy Mông", "山水蒙"), ("Cấn", "Cấn"): ("Cấn vi Sơn", "艮為山"), ("Cấn", "Khôn"): ("Sơn Địa Bác", "山地剝"),
    ("Khôn", "Càn"): ("Địa Thiên Thái", "地天泰"), ("Khôn", "Đoài"): ("Địa Trạch Lâm", "地澤臨"), ("Khôn", "Ly"): ("Địa Hỏa Minh Di", "地火明夷"), ("Khôn", "Chấn"): ("Địa Lôi Phục", "地雷復"), ("Khôn", "Tốn"): ("Địa Phong Thăng", "地風升"), ("Khôn", "Khảm"): ("Địa Thủy Sư", "地水師"), ("Khôn", "Cấn"): ("Địa Sơn Khiêm", "地山謙"), ("Khôn", "Khôn"): ("Khôn vi Địa", "坤為地"),
}

PALACES = ["Càn", "Khảm", "Cấn", "Chấn", "Tốn", "Ly", "Khôn", "Đoài"]
PALACE_ELEMENT = {"Càn": "Kim", "Đoài": "Kim", "Ly": "Hỏa", "Chấn": "Mộc", "Tốn": "Mộc", "Khảm": "Thủy", "Cấn": "Thổ", "Khôn": "Thổ"}
PALACE_RANK_NAMES = ["Bản cung", "Nhất thế", "Nhị thế", "Tam thế", "Tứ thế", "Ngũ thế", "Du hồn", "Quy hồn"]
NAJIA_BRANCHES = {
    "Càn": ["Tý", "Dần", "Thìn", "Ngọ", "Thân", "Tuất"], "Khảm": ["Dần", "Thìn", "Ngọ", "Thân", "Tuất", "Tý"], "Cấn": ["Thìn", "Ngọ", "Thân", "Tuất", "Tý", "Dần"], "Chấn": ["Tý", "Dần", "Thìn", "Ngọ", "Thân", "Tuất"],
    "Tốn": ["Sửu", "Hợi", "Dậu", "Mùi", "Tỵ", "Mão"], "Ly": ["Mão", "Sửu", "Hợi", "Dậu", "Mùi", "Tỵ"], "Khôn": ["Mùi", "Tỵ", "Mão", "Sửu", "Hợi", "Dậu"], "Đoài": ["Tỵ", "Mão", "Sửu", "Hợi", "Dậu", "Mùi"],
}
NAJIA_STEMS = {"Càn": ("Giáp", "Nhâm"), "Khảm": ("Mậu", "Mậu"), "Cấn": ("Bính", "Bính"), "Chấn": ("Canh", "Canh"), "Tốn": ("Tân", "Tân"), "Ly": ("Kỷ", "Kỷ"), "Khôn": ("Ất", "Quý"), "Đoài": ("Đinh", "Đinh")}
BRANCH_ELEMENT = {"Tý": "Thủy", "Sửu": "Thổ", "Dần": "Mộc", "Mão": "Mộc", "Thìn": "Thổ", "Tỵ": "Hỏa", "Ngọ": "Hỏa", "Mùi": "Thổ", "Thân": "Kim", "Dậu": "Kim", "Tuất": "Thổ", "Hợi": "Thủy"}
BRANCH_INDEX = {"Tý": 0, "Sửu": 1, "Dần": 2, "Mão": 3, "Thìn": 4, "Tỵ": 5, "Ngọ": 6, "Mùi": 7, "Thân": 8, "Dậu": 9, "Tuất": 10, "Hợi": 11}
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
ELEMENT_GENERATES = {"Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim", "Kim": "Thủy", "Thủy": "Mộc"}
ELEMENT_CONTROLS = {"Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim", "Kim": "Mộc"}

# Các bảng dưới đây là quy tắc tra trực tiếp, được giữ tường minh để có thể
# kiểm thử độc lập với phần trình bày báo cáo.
BRANCH_CLASH = {
    "Tý": "Ngọ", "Ngọ": "Tý", "Sửu": "Mùi", "Mùi": "Sửu",
    "Dần": "Thân", "Thân": "Dần", "Mão": "Dậu", "Dậu": "Mão",
    "Thìn": "Tuất", "Tuất": "Thìn", "Tỵ": "Hợi", "Hợi": "Tỵ",
}
BRANCH_COMBINE = {
    "Tý": "Sửu", "Sửu": "Tý", "Dần": "Hợi", "Hợi": "Dần",
    "Mão": "Tuất", "Tuất": "Mão", "Thìn": "Dậu", "Dậu": "Thìn",
    "Tỵ": "Thân", "Thân": "Tỵ", "Ngọ": "Mùi", "Mùi": "Ngọ",
}

# Tương hại và tương phá. Các bảng được khai báo hai chiều để mọi phép tra
# cặp địa chi có cùng một cách dùng như BRANCH_CLASH/BRANCH_COMBINE.
BRANCH_HARM = {
    "Tý": "Mùi", "Mùi": "Tý", "Sửu": "Ngọ", "Ngọ": "Sửu",
    "Dần": "Tỵ", "Tỵ": "Dần", "Mão": "Thìn", "Thìn": "Mão",
    "Thân": "Hợi", "Hợi": "Thân", "Dậu": "Tuất", "Tuất": "Dậu",
}
BRANCH_BREAK = {
    "Tý": "Dậu", "Dậu": "Tý", "Sửu": "Thìn", "Thìn": "Sửu",
    "Dần": "Hợi", "Hợi": "Dần", "Mão": "Ngọ", "Ngọ": "Mão",
    "Tỵ": "Thân", "Thân": "Tỵ", "Mùi": "Tuất", "Tuất": "Mùi",
}

# Tam hình được xét theo cặp trong hai bộ ba, cộng cặp Tý–Mão. Tự hình cần
# hai hào khác vị trí cùng mang một trong bốn chi bên dưới.
THREE_PUNISHMENT_GROUPS = (
    ("Dần", "Tỵ", "Thân"),
    ("Sửu", "Tuất", "Mùi"),
    ("Tý", "Mão"),
)
SELF_PUNISHMENT_BRANCHES = ("Thìn", "Ngọ", "Dậu", "Hợi")

# Tam hợp cục, ghi theo hành tạo thành. Điều kiện động/tĩnh để thành cục nằm
# trong rule engine, tách khỏi bảng tra thuần túy này.
THREE_HARMONY_GROUPS = {
    "Thủy": ("Thân", "Tý", "Thìn"),
    "Kim": ("Tỵ", "Dậu", "Sửu"),
    "Hỏa": ("Dần", "Ngọ", "Tuất"),
    "Mộc": ("Hợi", "Mão", "Mùi"),
}

SIX_RELATIONS_ORDER = ("Phụ mẫu", "Huynh đệ", "Tử tôn", "Thê tài", "Quan quỷ")

BRANCH_PAIR_RELATION_DEFINITIONS = {
    "Lục hợp": "Hai địa chi thuộc một cặp BRANCH_COMBINE.",
    "Lục xung": "Hai địa chi thuộc một cặp BRANCH_CLASH.",
    "Tam hình": "Hai địa chi khác nhau cùng thuộc một bộ THREE_PUNISHMENT_GROUPS.",
    "Tự hình": "Hai hào khác vị trí có cùng chi Thìn, Ngọ, Dậu hoặc Hợi.",
    "Tương hại": "Hai địa chi thuộc một cặp BRANCH_HARM.",
    "Tương phá": "Hai địa chi thuộc một cặp BRANCH_BREAK.",
}

THREE_HARMONY_FORMATION_DEFINITIONS = {
    "three-primary-moving": "Đủ ba chi trên quẻ chủ và cả ba chi được hào động/ám động kích hoạt.",
    "two-primary-moving-one-static": "Đủ ba chi trên quẻ chủ, hai chi được hào động/ám động kích hoạt.",
    "inner-transformation": "Hào 1 và 3 động; các chi chủ/biến tại hai vị trí hợp đủ bộ.",
    "outer-transformation": "Hào 4 và 6 động; các chi chủ/biến tại hai vị trí hợp đủ bộ.",
    "insufficient-active-lines": "Đủ ba chi nhưng có ít hơn hai hào động/ám động.",
    "missing-one-branch": "Mới có hai chi; thiếu một chi nên chưa thành cục.",
}

# Tiến/thoái thần: tám cặp cùng ngũ hành dùng cho hào động → hào biến.
ADVANCING_BRANCH = {
    "Hợi": "Tý", "Dần": "Mão", "Tỵ": "Ngọ", "Thân": "Dậu",
    "Sửu": "Thìn", "Thìn": "Mùi", "Mùi": "Tuất", "Tuất": "Sửu",
}
RETREATING_BRANCH = {
    "Tý": "Hợi", "Mão": "Dần", "Ngọ": "Tỵ", "Dậu": "Thân",
    "Thìn": "Sửu", "Mùi": "Thìn", "Tuất": "Mùi", "Sửu": "Tuất",
}

# Mộ/Tuyệt theo vòng Trường sinh. Thổ dùng quy ước Thủy–Thổ đồng cung của
# Tăng San Bốc Dịch: cùng mộ tại Thìn và tuyệt tại Tỵ.
ELEMENT_TOMB_BRANCH = {
    "Mộc": "Mùi", "Hỏa": "Tuất", "Thổ": "Thìn", "Kim": "Sửu", "Thủy": "Thìn",
}
ELEMENT_ABSOLUTE_BRANCH = {
    "Mộc": "Thân", "Hỏa": "Hợi", "Thổ": "Tỵ", "Kim": "Dần", "Thủy": "Tỵ",
}

# Định nghĩa nhãn P1.3. Hóa phá chỉ lấy Nguyệt phá; Nhật xung không tự động
# thành Nhật phá, nhất quán với policy đã chốt tại P1.1.
MOVING_LINE_RELATION_DEFINITIONS = {
    "Hồi đầu sinh": "Ngũ hành hào biến sinh ngũ hành hào chủ.",
    "Hồi đầu khắc": "Ngũ hành hào biến khắc ngũ hành hào chủ.",
    "Hóa đồng hành": "Hào chủ và hào biến cùng ngũ hành.",
    "Sinh xuất (hóa tiết khí)": "Ngũ hành hào chủ sinh ngũ hành hào biến.",
    "Khắc xuất": "Ngũ hành hào chủ khắc ngũ hành hào biến.",
    "Hóa tiến thần": "Cặp chi chủ→biến thuộc ADVANCING_BRANCH.",
    "Hóa thoái thần": "Cặp chi chủ→biến thuộc RETREATING_BRANCH.",
    "Hóa hợp": "Địa chi hào chủ lục hợp với địa chi hào biến.",
    "Hóa xung": "Địa chi hào chủ lục xung với địa chi hào biến.",
    "Hóa không": "Địa chi hào biến thuộc Tuần không của ngày gieo.",
    "Hóa phá": "Địa chi hào biến lục xung với Nguyệt kiến.",
    "Hóa mộ": "Địa chi hào biến là Mộ của ngũ hành hào chủ.",
    "Hóa tuyệt": "Địa chi hào biến là Tuyệt của ngũ hành hào chủ.",
    "Phục ngâm": "Địa chi hào chủ và hào biến giống nhau.",
    "Phản ngâm": "Địa chi hào chủ và hào biến lục xung nhau.",
}

# Trạng thái mùa được suy ra từ quan hệ giữa hành tháng (nguồn) và hành hào.
SEASONAL_STATE_RULES = {
    "same": "Vượng",
    "source_generates_line": "Tướng",
    "line_generates_source": "Hưu",
    "line_controls_source": "Tù",
    "source_controls_line": "Tử",
}

SIX_GODS_BY_STEM = {"Giáp": "Thanh Long", "Ất": "Thanh Long", "Bính": "Chu Tước", "Đinh": "Chu Tước", "Mậu": "Câu Trần", "Kỷ": "Đằng Xà", "Canh": "Bạch Hổ", "Tân": "Bạch Hổ", "Nhâm": "Huyền Vũ", "Quý": "Huyền Vũ"}
SIX_GODS_ORDER = ["Thanh Long", "Chu Tước", "Câu Trần", "Đằng Xà", "Bạch Hổ", "Huyền Vũ"]


def make_palace_map():
    result = {}
    for palace in PALACES:
        pure_trigram = TRIGRAMS[palace]
        bits = pure_trigram | (pure_trigram << 3)
        sequence = [bits]
        for position in range(5):
            bits ^= 1 << position
            sequence.append(bits)
        bits ^= 1 << 3
        sequence.append(bits)
        bits ^= 0b111
        sequence.append(bits)
        for rank, value in enumerate(sequence, start=1):
            lower, upper = TRIGRAM_BY_BITS[value & 7], TRIGRAM_BY_BITS[(value >> 3) & 7]
            result[value] = {"palace": palace, "rank": rank, "rank_name": PALACE_RANK_NAMES[rank - 1], "name_vi": HEX_NAMES[(upper, lower)][0], "name_han": HEX_NAMES[(upper, lower)][1], "upper": upper, "lower": lower}
    return result


PALACE_MAP = make_palace_map()

KING_WEN = {"乾為天": 1, "坤為地": 2, "水雷屯": 3, "山水蒙": 4, "水天需": 5, "天水訟": 6, "地水師": 7, "水地比": 8, "風天小畜": 9, "天澤履": 10, "地天泰": 11, "天地否": 12, "天火同人": 13, "火天大有": 14, "地山謙": 15, "雷地豫": 16, "澤雷隨": 17, "山風蠱": 18, "地澤臨": 19, "風地觀": 20, "火雷噬嗑": 21, "山火賁": 22, "山地剝": 23, "地雷復": 24, "天雷無妄": 25, "山天大畜": 26, "山雷頤": 27, "澤風大過": 28, "坎為水": 29, "離為火": 30, "澤山咸": 31, "雷風恆": 32, "天山遯": 33, "雷天大壯": 34, "火地晉": 35, "地火明夷": 36, "風火家人": 37, "火澤睽": 38, "水山蹇": 39, "雷水解": 40, "山澤損": 41, "風雷益": 42, "澤天夬": 43, "天風姤": 44, "澤地萃": 45, "地風升": 46, "澤水困": 47, "水風井": 48, "澤火革": 49, "火風鼎": 50, "震為雷": 51, "艮為山": 52, "風山漸": 53, "雷澤歸妹": 54, "雷火豐": 55, "火山旅": 56, "巽為風": 57, "兌為澤": 58, "風水渙": 59, "水澤節": 60, "風澤中孚": 61, "雷山小過": 62, "水火既濟": 63, "火水未濟": 64}


def king_wen_number(han_name):
    return KING_WEN.get(han_name, "?")
