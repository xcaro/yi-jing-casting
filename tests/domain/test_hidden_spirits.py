import unittest
from datetime import datetime, timedelta, timezone

from yi_jing.application.reading import ReadingBuilder
from yi_jing.domain.data import SIX_RELATIONS_ORDER
from yi_jing.domain.models import Hexagram
from yi_jing.infrastructure.calendar import SwissEphemerisCalendarProvider


REFERENCE_TIME = datetime(
    2026, 8, 22, 12, tzinfo=timezone(timedelta(hours=7))
)


class HiddenSpiritTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.calendar = SwissEphemerisCalendarProvider().for_timestamp(REFERENCE_TIME)
        cls.builder = ReadingBuilder()

    def reading(self, values):
        return self.builder.build(Hexagram.from_values(values), self.calendar)

    def test_pure_hexagram_has_all_relations_and_no_hidden_spirit(self):
        reading = self.reading((7, 7, 7, 7, 7, 7))
        self.assertEqual(reading.primary_metadata.name_vi, "Càn vi Thiên")
        self.assertEqual(reading.missing_relations, ())
        self.assertEqual(reading.hidden_spirits, ())

    def test_missing_relation_uses_pure_palace_najia_at_same_position(self):
        reading = self.reading((8, 8, 8, 8, 8, 7))
        self.assertEqual(reading.primary_metadata.name_vi, "Sơn Địa Bác")
        self.assertEqual(reading.missing_relations, ("Huynh đệ",))
        spirit = reading.hidden_spirits[0]
        self.assertEqual(spirit.position, 5)
        self.assertEqual(
            (spirit.hidden_row.stem, spirit.hidden_row.branch, spirit.hidden_row.element),
            ("Nhâm", "Thân", "Kim"),
        )
        self.assertEqual(spirit.flying_line.row.position, 5)
        self.assertEqual(spirit.flying_line.row.branch, "Tý")
        self.assertEqual(spirit.relation_label, "Phục sinh Phi")

    def test_multiple_missing_relations_each_receive_one_hidden_spirit(self):
        reading = self.reading((8, 8, 7, 7, 7, 7))
        self.assertEqual(reading.primary_metadata.name_vi, "Thiên Sơn Độn")
        self.assertEqual(reading.missing_relations, ("Tử tôn", "Thê tài"))
        self.assertEqual(
            [
                (spirit.position, spirit.hidden_row.six_relation)
                for spirit in reading.hidden_spirits
            ],
            [(1, "Tử tôn"), (2, "Thê tài")],
        )

    def test_all_four_flying_hidden_element_relations_occur(self):
        cases = {
            "hidden_generates_flying": (6, 6, 6, 6, 6, 7),
            "flying_controls_hidden": (6, 6, 6, 6, 7, 7),
            "hidden_controls_flying": (6, 6, 7, 6, 7, 7),
            "flying_generates_hidden": (6, 6, 7, 7, 6, 7),
        }
        for expected, values in cases.items():
            with self.subTest(expected=expected):
                relations = {spirit.relation for spirit in self.reading(values).hidden_spirits}
                self.assertIn(expected, relations)

    def test_hidden_and_flying_time_status_and_movement_are_available(self):
        reading = self.reading((6, 6, 6, 6, 6, 7))
        spirit = reading.hidden_spirits[0]
        self.assertTrue(spirit.hidden_status.labels)
        self.assertTrue(spirit.flying_line.status.labels)
        self.assertTrue(spirit.flying_line.row.is_moving)

    def test_all_64_hexagrams_have_exactly_the_absent_relations(self):
        for bits in range(64):
            values = tuple(7 if bits & (1 << index) else 8 for index in range(6))
            reading = self.reading(values)
            present = {line.row.six_relation for line in reading.primary_rows}
            expected_missing = tuple(
                relation for relation in SIX_RELATIONS_ORDER if relation not in present
            )
            with self.subTest(hexagram=reading.primary_metadata.name_vi):
                self.assertEqual(reading.missing_relations, expected_missing)
                self.assertEqual(
                    tuple(spirit.hidden_row.six_relation for spirit in reading.hidden_spirits),
                    expected_missing,
                )
                self.assertTrue(
                    all(
                        spirit.position == spirit.flying_line.row.position
                        for spirit in reading.hidden_spirits
                    )
                )


if __name__ == "__main__":
    unittest.main()
