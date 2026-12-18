import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone

from yi_jing.application.reading import ReadingBuilder
from yi_jing.domain.models import Hexagram, Reading
from yi_jing.infrastructure.calendar import SwissEphemerisCalendarProvider

REFERENCE_TIME = datetime(
    2026, 8, 22, 12, tzinfo=timezone(timedelta(hours=7))
)


class ReadingBuilderTests(unittest.TestCase):
    def setUp(self):
        self.calendar = SwissEphemerisCalendarProvider().for_timestamp(REFERENCE_TIME)

    def test_builder_returns_complete_domain_aggregate(self):
        reading = ReadingBuilder().build(
            Hexagram.from_values((9, 7, 8, 6, 7, 8)), self.calendar
        )
        self.assertIsInstance(reading, Reading)
        self.assertEqual(reading.primary.moving_positions, (1, 4))
        self.assertEqual(reading.changed.values, (8, 7, 8, 7, 7, 8))
        self.assertEqual(len(reading.primary_rows), 6)
        self.assertEqual(len(reading.changed_rows), 6)
        self.assertEqual(len(reading.moving_relations), 2)
        self.assertTrue(all(line.status.labels for line in reading.primary_rows))
        self.assertTrue(
            all(
                row.six_relation
                for row in (
                    *[line.row for line in reading.primary_rows],
                    *reading.changed_rows,
                )
            )
        )

    def test_changed_relations_keep_primary_palace_reference(self):
        reading = ReadingBuilder().build(Hexagram.from_values((9,) * 6), self.calendar)
        self.assertEqual(reading.primary_metadata.palace_element, "Kim")
        self.assertEqual(reading.changed_metadata.palace_element, "Thổ")
        self.assertEqual(
            [row.six_relation for row in reading.changed_rows],
            ["Phụ mẫu", "Quan quỷ", "Thê tài", "Phụ mẫu", "Tử tôn", "Huynh đệ"],
        )

    def test_same_polarities_keep_movement_and_day_specific_results_separate(self):
        builder = ReadingBuilder()
        stable = builder.build(Hexagram.from_values((7,) * 6), self.calendar)
        tomorrow = SwissEphemerisCalendarProvider().for_timestamp(
            REFERENCE_TIME + timedelta(days=1)
        )
        moving = builder.build(Hexagram.from_values((9,) * 6), tomorrow)
        self.assertEqual(stable.primary_metadata, moving.primary_metadata)
        self.assertEqual(stable.structural_analysis.primary, moving.structural_analysis.primary)
        self.assertEqual(stable.structural_analysis.single_line_changes, ())
        self.assertEqual(len(moving.structural_analysis.single_line_changes), 6)
        self.assertEqual(stable.changed.values, (7,) * 6)
        self.assertEqual(moving.changed.values, (8,) * 6)
        self.assertNotEqual(stable.primary_rows[0].status, moving.primary_rows[0].status)

    def test_inconsistent_metadata_rows_or_moving_positions_are_rejected(self):
        reading = ReadingBuilder().build(
            Hexagram.from_values((9, 7, 8, 6, 7, 8)), self.calendar
        )
        for field, value in (
            ("primary_metadata", reading.changed_metadata),
            ("changed_metadata", reading.primary_metadata),
            ("primary_rows", reading.primary_rows[::-1]),
            ("changed_rows", reading.changed_rows[::-1]),
            ("changed_rows", tuple(item.row for item in reading.primary_rows)),
            ("moving_relations", reading.moving_relations[:1] * 2),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                replace(reading, **{field: value})

    def test_absent_relation_cannot_disappear_from_both_hidden_lists(self):
        reading = ReadingBuilder().build(Hexagram.from_values((8, 8, 8, 8, 8, 7)), self.calendar)
        self.assertEqual(reading.missing_relations, ("Huynh đệ",))
        with self.assertRaises(ValueError):
            replace(reading, missing_relations=(), hidden_spirits=())


if __name__ == "__main__":
    unittest.main()
