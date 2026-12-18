#!/usr/bin/env python3
"""
Nguyên lý:
- Năm Can Chi đổi tại thời điểm tiết Lập Xuân (không phải Tết Nguyên Đán).
- Tháng Can Chi đổi tại mỗi "tiết" trong 12 tiết chính (Lập Xuân, Kinh Trập,
  Thanh Minh, Lập Hạ, Mang Chủng, Tiểu Thử, Lập Thu, Bạch Lộ, Hàn Lộ,
  Lập Đông, Đại Tuyết, Tiểu Hàn) — mỗi tiết cách nhau đúng 30 độ hoàng kinh
  của Mặt Trời (kinh độ mặt trời biểu kiến).
- Ngày Can Chi tính theo số ngày Julius (chu kỳ 60 ngày liên tục, không phụ
  thuộc lịch âm/dương).
- Giờ Can Chi tính theo quy tắc "Ngũ thử độn" dựa trên Can của ngày.

Kinh độ biểu kiến địa tâm của Mặt Trời được lấy từ Swiss Ephemeris
(PySwissEph), dùng để xác định thời điểm chuyển tiết khí chính xác hơn.
"""

from datetime import datetime, timedelta
from math import isfinite, ulp
from pathlib import Path

import swisseph as swe

from yi_jing.domain.reference_data import BRANCHES, STEMS


# Vietnamese aliases retained for the calendar formulas and public API.
CAN = STEMS
CHI = BRANCHES

MONTH_CHI_ORDER = ["Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi",
                    "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu"]

TIET_NAMES = ["Lập Xuân", "Kinh Trập", "Thanh Minh", "Lập Hạ", "Mang Chủng",
              "Tiểu Thử", "Lập Thu", "Bạch Lộ", "Hàn Lộ", "Lập Đông",
              "Đại Tuyết", "Tiểu Hàn"]

REF_YEAR = 1984

# Swiss Ephemeris honors an explicit SE_EPHE_PATH before this bundled dataset.
swe.set_ephe_path(str(Path(__file__).with_name("ephe")))


def sun_longitude_deg(jd):
    """Kinh độ biểu kiến địa tâm của Mặt Trời (độ, 0–360), tại JD theo UT1."""
    if not isfinite(jd):
        raise ValueError("Ngày Julius phải là một số hữu hạn")
    try:
        coordinates, flags = swe.calc_ut(jd, swe.SUN, swe.FLG_SWIEPH)
    except swe.Error as exc:
        raise ValueError(f"Swiss Ephemeris không tính được kinh độ Mặt Trời. {exc}") from exc
    # The Sun can still have FLG_SWIEPH when the Moon fell back to Moshier.
    planet_de = swe.get_current_file_data(0)[3]
    moon_de = swe.get_current_file_data(1)[3]
    if not flags & swe.FLG_SWIEPH or not planet_de or planet_de != moon_de:
        raise ValueError(
            "Thiếu dữ liệu hành tinh và Mặt Trăng cùng phiên bản Swiss Ephemeris "
            "cho thời điểm này. Kiểm tra SE_EPHE_PATH."
        )
    return coordinates[0] % 360.0


def julian_date(year, month, day, hour=12, minute=0, second=0):
    """Julian Date (UT) theo công thức Meeus."""
    if month <= 2:
        year -= 1
        month += 12
    A = year // 100
    B = 2 - A + A // 4
    day_frac = day + (hour + minute / 60.0 + second / 3600.0) / 24.0
    jd = (int(365.25 * (year + 4716)) + int(30.6001 * (month + 1))
          + day_frac + B - 1524.5)
    return jd


def jdn_noon(year, month, day):
    """Số ngày Julius nguyên (JDN) — dùng để tính Can Chi ngày theo chu kỳ 60 ngày."""
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    jdn = (day + (153 * m + 2) // 5 + 365 * y + y // 4
           - y // 100 + y // 400 - 32045)
    return jdn


def tiet_index(jd):
    """
    Trả về chỉ số tiết (0-11) mà thời điểm jd đang nằm trong đó.
    0 = Lập Xuân ... 11 = Tiểu Hàn.
    Mỗi khoảng tiết rộng 30 độ hoàng kinh, bắt đầu từ kinh độ tuyệt đối 315°.
    """
    L = sun_longitude_deg(jd)
    shifted = (L - 315.0) % 360.0
    return int(shifted // 30.0)


def _term_at_utc(utc: datetime) -> int:
    try:
        _, jd_ut1 = swe.utc_to_jd(
            utc.year, utc.month, utc.day, utc.hour, utc.minute,
            utc.second + utc.microsecond / 1_000_000, swe.GREG_CAL,
        )
    except swe.Error as exc:
        raise ValueError(f"Swiss Ephemeris không đổi được UTC sang UT1. {exc}") from exc

    # UTC → TT → UT1 and the ephemeris use double-precision Julian dates.
    # Do not pick a month if rounding those conversions can cross a boundary.
    margin = 2 * ulp(jd_ut1)
    before = tiet_index(jd_ut1 - margin)
    after = tiet_index(jd_ut1 + margin)
    if before != after:
        raise ValueError(
            "Thời điểm quá sát mốc chuyển tiết để xác định tháng với độ chính xác hiện có."
        )
    return before


def year_ganzhi(bazi_year):
    """bazi_year: năm dương lịch đã hiệu chỉnh theo mốc Lập Xuân."""
    diff = bazi_year - REF_YEAR
    can_idx = diff % 10
    chi_idx = diff % 12
    return can_idx, chi_idx


def month_ganzhi(year_can_idx, ti):
    """ti: chỉ số tiết 0-11 (0 = Lập Xuân / tháng Dần)."""
    start_can = ((year_can_idx % 5) * 2 + 2) % 10
    can_idx = (start_can + ti) % 10
    return can_idx, MONTH_CHI_ORDER[ti]


def day_ganzhi(jdn):
    can_idx = (jdn + 9) % 10
    chi_idx = (jdn + 1) % 12
    return can_idx, chi_idx


def hour_ganzhi(day_can_idx, hour):
    """hour: giờ theo đồng hồ 0-23 (giờ địa phương)."""
    chi_idx = ((hour + 1) // 2) % 12
    start_can = ((day_can_idx % 5) * 2) % 10
    can_idx = (start_can + chi_idx) % 10
    return can_idx, chi_idx


def get_ganzhi(
    year, month, day, hour=12, minute=0, tz_offset=7.0, day_boundary="zi",
    *, second=0, microsecond=0,
):
    """Tính Can Chi năm/tháng/ngày/giờ theo tiết khí cho một thời điểm dương lịch."""
    if day_boundary not in ("zi", "midnight"):
        raise ValueError("day_boundary phải là 'zi' hoặc 'midnight'")
    if type(tz_offset) not in (int, float) or not -24 < tz_offset < 24:
        raise ValueError("Độ lệch múi giờ UTC phải lớn hơn -24 và nhỏ hơn 24 giờ")
    try:
        local = datetime(year, month, day, hour, minute, second, microsecond)
        utc = local - timedelta(hours=tz_offset)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Ngày/giờ không hợp lệ") from exc

    ti = _term_at_utc(utc)
    # Trước Lập Xuân, đầu năm dương lịch vẫn thuộc tháng Tý hoặc Sửu.
    # Dùng cùng một kết quả chuyển tiết cho cả trụ năm và trụ tháng.
    before_lap_xuan = month <= 2 and MONTH_CHI_ORDER[ti] in ("Tý", "Sửu")
    bazi_year = year - 1 if before_lap_xuan else year

    year_can_idx, year_chi_idx = year_ganzhi(bazi_year)
    month_can_idx, month_chi_name = month_ganzhi(year_can_idx, ti)
    month_chi_idx = CHI.index(month_chi_name)

    jdn = jdn_noon(year, month, day)
    if day_boundary == "zi" and hour >= 23:
        jdn += 1
    day_can_idx, day_chi_idx = day_ganzhi(jdn)

    hour_can_idx, hour_chi_idx = hour_ganzhi(day_can_idx, hour)

    timespec = "auto" if second or microsecond else "minutes"
    return {
        "input": f"{local.isoformat(' ', timespec=timespec)} (UTC{tz_offset:+})",
        "tiet_khi_hien_tai": TIET_NAMES[ti],
        "nam": f"{CAN[year_can_idx]} {CHI[year_chi_idx]}",
        "thang": f"{CAN[month_can_idx]} {CHI[month_chi_idx]}",
        "ngay": f"{CAN[day_can_idx]} {CHI[day_chi_idx]}",
        "gio": f"{CAN[hour_can_idx]} {CHI[hour_chi_idx]}",
    }


def find_lap_xuan_boundary(year, search_span_days=40):
    """Find the transition into Lập Xuân (solar-term index 0)."""
    target_index = 0
    center_jd = julian_date(year, 2, 4, 0, 0)
    # Avoid requesting the previous year's ephemeris at the start of a file.
    lo = max(center_jd - search_span_days, julian_date(year, 1, 1))
    hi = center_jd + search_span_days

    def idx_at(jd):
        return tiet_index(jd)

    step = 1.0
    prev = idx_at(lo)
    found_a, found_b = None, None
    t = lo
    while t <= hi:
        cur = idx_at(t)
        if prev != target_index and cur == target_index:
            found_a, found_b = t - step, t
            break
        prev = cur
        t += step
    if found_a is None:
        raise RuntimeError(f"Không tìm thấy biên Lập Xuân cho năm {year}")

    for _ in range(40):
        mid = (found_a + found_b) / 2.0
        if idx_at(mid) == target_index:
            found_b = mid
        else:
            found_a = mid
    return found_b
