import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from yi_jing.infrastructure.calendar import SwissEphemerisCalendarProvider


REFERENCE_TIME = datetime(
    2026, 8, 22, 12, tzinfo=timezone(timedelta(hours=7))
)


class CalendarProviderTests(unittest.TestCase):
    def test_timestamp_is_calculated_exactly_once(self):
        details = {
            "input": "2026-08-22 12:00 (UTC+7.0)",
            "tiet_khi_hien_tai": "Lập Thu",
            "nam": "Bính Ngọ",
            "thang": "Bính Thân",
            "ngay": "Mậu Thìn",
            "gio": "Mậu Ngọ",
        }
        with patch(
            "yi_jing.infrastructure.calendar.ganzhi_details_for_timestamp",
            return_value=details,
        ) as calculate:
            calendar = SwissEphemerisCalendarProvider().for_timestamp(REFERENCE_TIME)

        calculate.assert_called_once_with(REFERENCE_TIME, day_boundary="zi")
        self.assertEqual(str(calendar.day), "Mậu Thìn")


if __name__ == "__main__":
    unittest.main()
