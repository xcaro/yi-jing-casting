import io
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone

from calendar_utils import ganzhi_details_for_timestamp, ganzhi_for_timestamp
from report import print_report
from sexagenary import (
    MONTH_CHI_ORDER,
    TIET_NAMES,
    get_ganzhi,
    julian_date,
    tiet_index,
)


JULIAN_DATE_AT_UNIX_EPOCH = 2440587.5


def datetime_utc_from_julian_date(jd):
    return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(
        days=jd - JULIAN_DATE_AT_UNIX_EPOCH
    )


def ganzhi_at_julian_date(jd, tz_offset=7):
    local_dt = datetime_utc_from_julian_date(jd) + timedelta(hours=tz_offset)
    return get_ganzhi(
        local_dt.year,
        local_dt.month,
        local_dt.day,
        local_dt.hour,
        local_dt.minute,
        tz_offset=tz_offset,
    )


def find_term_boundaries(year):
    """Find all 12 principal-term transitions in a Gregorian year."""
    start = julian_date(year, 1, 1, 0, 0)
    end = julian_date(year + 1, 1, 1, 0, 0)
    boundaries = {}
    previous_jd = start
    previous_index = tiet_index(previous_jd)
    current_jd = start + 1

    while current_jd <= end and len(boundaries) < 12:
        current_index = tiet_index(current_jd)
        if current_index != previous_index:
            low, high = previous_jd, current_jd
            for _ in range(40):
                middle = (low + high) / 2
                if tiet_index(middle) == current_index:
                    high = middle
                else:
                    low = middle
            boundaries[current_index] = high
        previous_jd = current_jd
        previous_index = current_index
        current_jd += 1

    return boundaries


class CalendarBoundaryTests(unittest.TestCase):
    def test_same_instant_preserves_year_month_and_solar_term_across_timezones(self):
        instant = datetime(2026, 8, 22, 5, 30, tzinfo=timezone.utc)
        vietnam_time = instant.astimezone(timezone(timedelta(hours=7)))

        utc_result = ganzhi_details_for_timestamp(instant)
        vietnam_result = ganzhi_details_for_timestamp(vietnam_time)

        self.assertEqual(utc_result["tiet_khi_hien_tai"], vietnam_result["tiet_khi_hien_tai"])
        self.assertEqual(utc_result["nam"], vietnam_result["nam"])
        self.assertEqual(utc_result["thang"], vietnam_result["thang"])
        self.assertEqual(utc_result["ngay"], vietnam_result["ngay"])
        self.assertIn("UTC+0.0", utc_result["input"])
        self.assertIn("UTC+7.0", vietnam_result["input"])

    def test_all_12_principal_solar_term_boundaries_change_month(self):
        boundaries = find_term_boundaries(2026)
        self.assertEqual(set(boundaries), set(range(12)))

        for term_index, boundary_jd in boundaries.items():
            before = ganzhi_at_julian_date(boundary_jd - 10 / 1440)
            after = ganzhi_at_julian_date(boundary_jd + 10 / 1440)
            with self.subTest(term=TIET_NAMES[term_index]):
                self.assertNotEqual(before["tiet_khi_hien_tai"], after["tiet_khi_hien_tai"])
                self.assertEqual(after["tiet_khi_hien_tai"], TIET_NAMES[term_index])
                self.assertEqual(after["thang"].split()[1], MONTH_CHI_ORDER[term_index])
                self.assertNotEqual(before["thang"], after["thang"])

    def test_lap_xuan_changes_bazi_year(self):
        boundary_jd = find_term_boundaries(2026)[0]
        before = ganzhi_at_julian_date(boundary_jd - 10 / 1440)
        after = ganzhi_at_julian_date(boundary_jd + 10 / 1440)

        self.assertEqual(before["tiet_khi_hien_tai"], "Tiểu Hàn")
        self.assertEqual(after["tiet_khi_hien_tai"], "Lập Xuân")
        self.assertNotEqual(before["nam"], after["nam"])


class DayBoundaryTests(unittest.TestCase):
    def test_zi_is_default_and_changes_day_at_23_hours(self):
        tz = timezone(timedelta(hours=7))
        at_2230 = datetime(2026, 8, 22, 22, 30, tzinfo=tz)
        at_2330 = datetime(2026, 8, 22, 23, 30, tzinfo=tz)
        next_day = datetime(2026, 8, 23, 0, 30, tzinfo=tz)

        default_2230 = ganzhi_details_for_timestamp(at_2230)
        midnight_2230 = ganzhi_details_for_timestamp(at_2230, day_boundary="midnight")
        default_2330 = ganzhi_details_for_timestamp(at_2330)
        midnight_2330 = ganzhi_details_for_timestamp(at_2330, day_boundary="midnight")
        next_day_at_midnight = ganzhi_details_for_timestamp(
            next_day, day_boundary="midnight"
        )

        self.assertEqual(default_2230["ngay"], midnight_2230["ngay"])
        self.assertNotEqual(default_2330["ngay"], midnight_2330["ngay"])
        self.assertEqual(default_2330["ngay"], next_day_at_midnight["ngay"])

    def test_midnight_boundary_propagates_to_pair_api(self):
        dt = datetime(2026, 8, 22, 23, 30, tzinfo=timezone(timedelta(hours=7)))
        details = ganzhi_details_for_timestamp(dt, day_boundary="midnight")
        pairs = ganzhi_for_timestamp(dt, day_boundary="midnight")
        self.assertEqual(" ".join(pairs["day"]), details["ngay"])

    def test_report_displays_and_uses_default_zi_convention(self):
        dt = datetime(2026, 8, 22, 23, 30, tzinfo=timezone(timedelta(hours=7)))
        expected_day = ganzhi_details_for_timestamp(dt)["ngay"]
        output = io.StringIO()

        with redirect_stdout(output):
            print_report([7, 8, 7, 8, 7, 8], dt)

        report = output.getvalue()
        self.assertIn(f"Ngày Can Chi   : {expected_day}", report)
        self.assertIn(f"Nhật thần      : {expected_day}", report)
        self.assertIn("Đổi ngày lúc   : 23:00 (đầu giờ Tý)", report)

    def test_invalid_day_boundary_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "day_boundary"):
            get_ganzhi(2026, 8, 22, day_boundary="invalid")


if __name__ == "__main__":
    unittest.main()
