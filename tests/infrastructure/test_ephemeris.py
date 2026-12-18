"""Cross-check the bundled DE441 data and all 7,200 month transitions."""

import hashlib
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import swisseph as swe

from yi_jing.infrastructure import sexagenary
from yi_jing.infrastructure.calendar import ganzhi_details_for_timestamp


def crossing_utc(year, month):
    """Solve for the angle directly, independently of the interval lookup."""
    target = (285 + 30 * (month - 1)) % 360
    start = swe.julday(year, month, 1, 0)
    if year < 1972:
        # Swiss Ephemeris treats civil time before 1972 as UT1. Use DE441's
        # tidal acceleration, which can differ from the TT converter's default.
        ut = swe.solcross_ut(target, start, swe.FLG_SWIEPH)
        y, m, d, hour = swe.revjul(ut)
        return datetime(y, m, d, tzinfo=timezone.utc) + timedelta(hours=hour)
    tt = swe.solcross(target, start, swe.FLG_SWIEPH)
    y, m, d, h, minute, second = swe.jdet_to_utc(tt)
    return datetime(y, m, d, h, minute, tzinfo=timezone.utc) + timedelta(seconds=second)


class EphemerisTests(unittest.TestCase):
    def test_bundled_file_integrity(self):
        folder = Path(sexagenary.__file__).with_name("ephe")
        expected = {
            "sepl_18.se1": "9f057b316b1890a7f9340d0bf92db96edbab4939dbcc54762b62f6a70a059eb0",
            "semo_18.se1": "1ca07bd67c24374d77226180c20a4f9996cba013697894810518e7eb582ca4f7",
        }
        for name, digest in expected.items():
            self.assertEqual(hashlib.sha256((folder / name).read_bytes()).hexdigest(), digest, name)

    def test_julian_days_stay_consecutive_across_leap_years_and_centuries(self):
        start = date(1800, 1, 1)
        first_jdn = 2378497
        for delta in range((date(2400, 1, 1) - start).days):
            day = start + timedelta(days=delta)
            args = day.year, day.month, day.day
            self.assertEqual(sexagenary.jdn_noon(*args), first_jdn + delta, day)
            self.assertEqual(sexagenary.julian_date(*args), first_jdn + delta, day)

    def test_every_solar_month_on_both_sides_of_the_boundary(self):
        stems = "Giáp Ất Bính Đinh Mậu Kỷ Canh Tân Nhâm Quý".split()
        branches = "Tý Sửu Dần Mão Thìn Tỵ Ngọ Mùi Thân Dậu Tuất Hợi".split()

        def pair(index):
            return f"{stems[index % 10]} {branches[index % 12]}"

        for year in range(1800, 2400):
            for month in range(1, 13):
                instant = crossing_utc(year, month)
                for micros, index in ((-200, month - 1), (200, month)):
                    query = instant + timedelta(microseconds=micros)
                    result = ganzhi_details_for_timestamp(query)
                    # January 1984 crosses into Ất Sửu. Months advance continuously.
                    self.assertEqual(result["thang"], pair(12 * (year - 1984) + index), query)
                    self.assertEqual(result["nam"], pair(year - 1984 - (index < 2)), query)
                    expected_term = sexagenary.TIET_NAMES[(index - 2) % 12]
                    self.assertEqual(result["tiet_khi_hien_tai"], expected_term, query)
                with self.assertRaisesRegex(ValueError, "chuyển tiết", msg=str(instant)):
                    ganzhi_details_for_timestamp(instant)
