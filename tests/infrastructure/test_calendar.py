import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import swisseph as swe

from yi_jing.domain.reference_data import BRANCHES, STEMS
from yi_jing.infrastructure.calendar import (
    ganzhi_details_for_timestamp,
    ganzhi_for_timestamp,
)
from yi_jing.infrastructure.sexagenary import (
    CAN,
    CHI,
    MONTH_CHI_ORDER,
    TIET_NAMES,
    find_lap_xuan_boundary,
    get_ganzhi,
    julian_date,
    tiet_index,
)


def datetime_utc_from_julian_date(jd):
    year, month, day, hour, minute, second = swe.jdut1_to_utc(jd)
    return datetime(year, month, day, hour, minute, tzinfo=timezone.utc) + timedelta(seconds=second)


def ganzhi_at_julian_date(jd, tz_offset=7):
    zone = timezone(timedelta(hours=tz_offset))
    return ganzhi_details_for_timestamp(datetime_utc_from_julian_date(jd).astimezone(zone))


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
    def test_calendar_uses_the_canonical_stem_and_branch_tables(self):
        self.assertIs(CAN, STEMS)
        self.assertIs(CHI, BRANCHES)

    def test_lap_xuan_boundary_finder_brackets_the_transition(self):
        for year in (1800, 2026, 2399):
            with self.subTest(year=year):
                boundary = find_lap_xuan_boundary(year)
                self.assertNotEqual(tiet_index(boundary - 1 / 86400), 0)
                self.assertEqual(tiet_index(boundary + 1 / 86400), 0)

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
            before = ganzhi_at_julian_date(boundary_jd - 1 / 86400)
            after = ganzhi_at_julian_date(boundary_jd + 1 / 86400)
            with self.subTest(term=TIET_NAMES[term_index]):
                self.assertNotEqual(before["tiet_khi_hien_tai"], after["tiet_khi_hien_tai"])
                self.assertEqual(after["tiet_khi_hien_tai"], TIET_NAMES[term_index])
                self.assertEqual(after["thang"].split()[1], MONTH_CHI_ORDER[term_index])
                self.assertNotEqual(before["thang"], after["thang"])

    def test_lap_xuan_changes_year_and_month_within_the_same_minute(self):
        # Swiss Ephemeris DE441, apparent longitude 315° at ~20:02:07.9284 UTC.
        before = datetime.fromisoformat("2026-02-04T03:02:07.928000+07:00")
        after = datetime.fromisoformat("2026-02-04T03:02:07.929000+07:00")
        for zone in (before.tzinfo, timezone.utc, timezone(timedelta(hours=-5))):
            with self.subTest(zone=zone):
                first = ganzhi_details_for_timestamp(before.astimezone(zone))
                last = ganzhi_details_for_timestamp(after.astimezone(zone))
                self.assertEqual((first["nam"], first["thang"]), ("Ất Tỵ", "Kỷ Sửu"))
                self.assertEqual((last["nam"], last["thang"]), ("Bính Ngọ", "Canh Dần"))
                self.assertIn(":07.929000", last["input"])
                if zone.utcoffset(None) == timedelta(hours=-5):
                    self.assertIn("UTC-5.0", last["input"])

    def test_invalid_civil_dates_times_and_offsets_are_rejected(self):
        for args in (
            (2026, 2, 29), (2026, 13, 1), (2026, 1, 0),
            (2026, 1, 1, 24), (2026, 1, 1, 12, 60),
            (2026, 1, 1, 12, 0, 24), (2026, 1, 1, 12, 0, -24),
            (2026, 1, 1, 12, 0, float("nan")),
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                get_ganzhi(*args)

    def test_unavailable_ephemeris_is_a_calendar_error(self):
        with patch.object(swe, "calc_ut", side_effect=swe.Error("missing file")):
            with self.assertRaisesRegex(ValueError, "Swiss Ephemeris"):
                get_ganzhi(3200, 1, 1)

    def test_fallback_to_analytic_planets_or_moon_is_rejected(self):
        with patch.object(swe, "calc_ut", return_value=((315.0,), swe.FLG_MOSEPH)):
            with self.assertRaisesRegex(ValueError, "Swiss Ephemeris"):
                get_ganzhi(2026, 2, 4)
        with patch.object(swe, "get_current_file_data", return_value=("", 0, 0, 0)):
            with self.assertRaisesRegex(ValueError, "Swiss Ephemeris"):
                get_ganzhi(2026, 2, 4)

    def test_fixed_2026_solar_term_brackets_change_to_expected_month(self):
        # Fixed UTC+7 brackets are independent regression fixtures. They keep
        # this test from locating its expectations with tiet_index itself.
        cases = (
            (
                "2026-01-05T14:00:00+07:00",
                "2026-01-05T16:00:00+07:00",
                "Tiểu Hàn",
                "Sửu",
            ),
            (
                "2026-02-04T02:00:00+07:00",
                "2026-02-04T04:00:00+07:00",
                "Lập Xuân",
                "Dần",
            ),
            (
                "2026-03-05T20:00:00+07:00",
                "2026-03-05T22:00:00+07:00",
                "Kinh Trập",
                "Mão",
            ),
            (
                "2026-04-05T00:00:00+07:00",
                "2026-04-05T03:00:00+07:00",
                "Thanh Minh",
                "Thìn",
            ),
            (
                "2026-05-05T17:00:00+07:00",
                "2026-05-05T20:00:00+07:00",
                "Lập Hạ",
                "Tỵ",
            ),
            (
                "2026-06-05T21:00:00+07:00",
                "2026-06-05T23:30:00+07:00",
                "Mang Chủng",
                "Ngọ",
            ),
            (
                "2026-07-07T08:00:00+07:00",
                "2026-07-07T10:00:00+07:00",
                "Tiểu Thử",
                "Mùi",
            ),
            (
                "2026-08-07T18:00:00+07:00",
                "2026-08-07T20:00:00+07:00",
                "Lập Thu",
                "Thân",
            ),
            (
                "2026-09-07T21:00:00+07:00",
                "2026-09-07T23:00:00+07:00",
                "Bạch Lộ",
                "Dậu",
            ),
            (
                "2026-10-08T12:00:00+07:00",
                "2026-10-08T15:00:00+07:00",
                "Hàn Lộ",
                "Tuất",
            ),
            (
                "2026-11-07T16:00:00+07:00",
                "2026-11-07T18:00:00+07:00",
                "Lập Đông",
                "Hợi",
            ),
            (
                "2026-12-07T09:00:00+07:00",
                "2026-12-07T11:00:00+07:00",
                "Đại Tuyết",
                "Tý",
            ),
        )

        for before_text, after_text, expected_term, expected_branch in cases:
            before = ganzhi_details_for_timestamp(
                datetime.fromisoformat(before_text)
            )
            after = ganzhi_details_for_timestamp(
                datetime.fromisoformat(after_text)
            )
            with self.subTest(term=expected_term):
                self.assertNotEqual(before["thang"], after["thang"])
                self.assertNotEqual(before["tiet_khi_hien_tai"], expected_term)
                self.assertEqual(after["tiet_khi_hien_tai"], expected_term)
                self.assertEqual(after["thang"].split()[1], expected_branch)

    def test_lap_xuan_changes_bazi_year(self):
        boundary_jd = find_term_boundaries(2026)[0]
        before = ganzhi_at_julian_date(boundary_jd - 10 / 1440)
        after = ganzhi_at_julian_date(boundary_jd + 10 / 1440)

        self.assertEqual(before["tiet_khi_hien_tai"], "Tiểu Hàn")
        self.assertEqual(after["tiet_khi_hien_tai"], "Lập Xuân")
        self.assertNotEqual(before["nam"], after["nam"])


class DayBoundaryTests(unittest.TestCase):
    def test_day_and_hour_at_zi_and_midnight_across_new_year(self):
        cases = (
            ("2026-12-31T22:59:59.999999", ("Kỷ Mão", "Ất Hợi"), ("Kỷ Mão", "Ất Hợi")),
            ("2026-12-31T23:00:00", ("Canh Thìn", "Bính Tý"), ("Kỷ Mão", "Giáp Tý")),
            ("2026-12-31T23:59:59.999999", ("Canh Thìn", "Bính Tý"), ("Kỷ Mão", "Giáp Tý")),
            ("2027-01-01T00:00:00", ("Canh Thìn", "Bính Tý"), ("Canh Thìn", "Bính Tý")),
        )
        for local, zi, midnight in cases:
            dt = datetime.fromisoformat(local + "+07:00")
            for policy, expected in (("zi", zi), ("midnight", midnight)):
                with self.subTest(dt=dt, policy=policy):
                    result = ganzhi_details_for_timestamp(dt, day_boundary=policy)
                    self.assertEqual((result["ngay"], result["gio"]), expected)
                    self.assertEqual((result["nam"], result["thang"]), ("Bính Ngọ", "Canh Tý"))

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

    def test_invalid_day_boundary_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "day_boundary"):
            get_ganzhi(2026, 8, 22, day_boundary="invalid")


if __name__ == "__main__":
    unittest.main()
