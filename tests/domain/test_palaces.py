import unittest

from yi_jing.domain.reference_data import (
    PALACE_MAP,
    PALACE_RANK_NAMES,
    PALACES,
    TRIGRAMS,
)
from yi_jing.domain.rules import palace_world_to_shiying


EXPECTED_PALACE_SEQUENCES = {
    "Càn": [
        "乾為天", "天風姤", "天山遯", "天地否",
        "風地觀", "山地剝", "火地晉", "火天大有",
    ],
    "Khảm": [
        "坎為水", "水澤節", "水雷屯", "水火既濟",
        "澤火革", "雷火豐", "地火明夷", "地水師",
    ],
    "Cấn": [
        "艮為山", "山火賁", "山天大畜", "山澤損",
        "火澤睽", "天澤履", "風澤中孚", "風山漸",
    ],
    "Chấn": [
        "震為雷", "雷地豫", "雷水解", "雷風恆",
        "地風升", "水風井", "澤風大過", "澤雷隨",
    ],
    "Tốn": [
        "巽為風", "風天小畜", "風火家人", "風雷益",
        "天雷無妄", "火雷噬嗑", "山雷頤", "山風蠱",
    ],
    "Ly": [
        "離為火", "火山旅", "火風鼎", "火水未濟",
        "山水蒙", "風水渙", "天水訟", "天火同人",
    ],
    "Khôn": [
        "坤為地", "地雷復", "地澤臨", "地天泰",
        "雷天大壯", "澤天夬", "水天需", "水地比",
    ],
    "Đoài": [
        "兌為澤", "澤水困", "澤地萃", "澤山咸",
        "水山蹇", "地山謙", "雷山小過", "雷澤歸妹",
    ],
}

EXPECTED_SHI_YING = {
    1: (6, 3),
    2: (1, 4),
    3: (2, 5),
    4: (3, 6),
    5: (4, 1),
    6: (5, 2),
    7: (4, 1),
    8: (3, 6),
}


class PalaceMapTests(unittest.TestCase):
    def test_all_palaces_and_all_64_bit_patterns_are_present(self):
        self.assertEqual(set(PALACES), set(EXPECTED_PALACE_SEQUENCES))
        self.assertEqual(set(PALACE_MAP), set(range(64)))
        self.assertEqual(len(PALACE_MAP), 64)

    def test_expected_eight_hexagrams_in_each_palace(self):
        actual = {
            palace: [
                next(
                    info["name_han"]
                    for info in PALACE_MAP.values()
                    if info["palace"] == palace and info["rank"] == rank
                )
                for rank in range(1, 9)
            ]
            for palace in EXPECTED_PALACE_SEQUENCES
        }
        self.assertEqual(actual, EXPECTED_PALACE_SEQUENCES)

    def test_rank_names(self):
        self.assertEqual(
            PALACE_RANK_NAMES,
            [
                "Bản cung", "Nhất thế", "Nhị thế", "Tam thế",
                "Tứ thế", "Ngũ thế", "Du hồn", "Quy hồn",
            ],
        )
        for info in PALACE_MAP.values():
            with self.subTest(name=info["name_han"]):
                self.assertEqual(info["rank_name"], PALACE_RANK_NAMES[info["rank"] - 1])

    def test_shi_ying_positions_for_all_ranks(self):
        for rank, expected in EXPECTED_SHI_YING.items():
            with self.subTest(rank=rank):
                self.assertEqual(palace_world_to_shiying(rank), expected)

    def test_palace_transformation_sequence(self):
        expected_changed_bits = [0, 1, 2, 3, 4, 3]
        for palace in EXPECTED_PALACE_SEQUENCES:
            entries = sorted(
                (
                    (info["rank"], bits)
                    for bits, info in PALACE_MAP.items()
                    if info["palace"] == palace
                )
            )
            bit_patterns = [bits for _rank, bits in entries]
            pure = TRIGRAMS[palace] | (TRIGRAMS[palace] << 3)
            self.assertEqual(bit_patterns[0], pure)

            for index, changed_bit in enumerate(expected_changed_bits):
                with self.subTest(palace=palace, transition=index + 1):
                    self.assertEqual(
                        bit_patterns[index] ^ bit_patterns[index + 1],
                        1 << changed_bit,
                    )

            # Du hồn → Quy hồn changes all three lines of the lower trigram.
            self.assertEqual(bit_patterns[6] ^ bit_patterns[7], 0b111)


if __name__ == "__main__":
    unittest.main()
