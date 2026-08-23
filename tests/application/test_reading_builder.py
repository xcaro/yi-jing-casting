import unittest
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


if __name__ == "__main__":
    unittest.main()
