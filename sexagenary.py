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

import argparse
from datetime import datetime

import swisseph as swe

CAN = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]

MONTH_CHI_ORDER = ["Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi",
                    "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu"]

TIET_NAMES = ["Lập Xuân", "Kinh Trập", "Thanh Minh", "Lập Hạ", "Mang Chủng",
              "Tiểu Thử", "Lập Thu", "Bạch Lộ", "Hàn Lộ", "Lập Đông",
              "Đại Tuyết", "Tiểu Hàn"]

REF_YEAR = 1984


def sun_longitude_deg(jd):
    """Kinh độ biểu kiến địa tâm của Mặt Trời (độ, 0–360), tại JD theo UT."""
    coordinates, _ = swe.calc_ut(jd, swe.SUN, swe.FLG_SWIEPH)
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
    year, month, day, hour=12, minute=0, tz_offset=7.0, day_boundary="zi"
):
    """Tính Can Chi năm/tháng/ngày/giờ theo tiết khí cho một thời điểm dương lịch."""
    if day_boundary not in ("zi", "midnight"):
        raise ValueError("day_boundary phải là 'zi' hoặc 'midnight'")

    jd_ut = julian_date(year, month, day, hour, minute) - tz_offset / 24.0
    ti = tiet_index(jd_ut)

    bazi_year = year if ti not in (10, 11) or month >= 2 else year
    lap_xuan_jd = find_term_boundary(year, 0)
    if jd_ut < lap_xuan_jd:
        bazi_year = year - 1
    else:
        bazi_year = year

    year_can_idx, year_chi_idx = year_ganzhi(bazi_year)
    month_can_idx, month_chi_name = month_ganzhi(year_can_idx, ti)
    month_chi_idx = CHI.index(month_chi_name)

    day_for_jdn = (year, month, day)
    if day_boundary == "zi" and hour >= 23:
        nd = datetime(year, month, day) 
        from datetime import timedelta
        nd2 = nd + timedelta(days=1)
        day_for_jdn = (nd2.year, nd2.month, nd2.day)

    jdn = jdn_noon(*day_for_jdn)
    day_can_idx, day_chi_idx = day_ganzhi(jdn)

    hour_can_idx, hour_chi_idx = hour_ganzhi(day_can_idx, hour)

    return {
        "input": f"{year:04d}-{month:02d}-{day:02d} {hour:02d}:{minute:02d} (UTC+{tz_offset})",
        "tiet_khi_hien_tai": TIET_NAMES[ti],
        "nam": f"{CAN[year_can_idx]} {CHI[year_chi_idx]}",
        "thang": f"{CAN[month_can_idx]} {CHI[month_chi_idx]}",
        "ngay": f"{CAN[day_can_idx]} {CHI[day_chi_idx]}",
        "gio": f"{CAN[hour_can_idx]} {CHI[hour_chi_idx]}",
    }


def find_term_boundary(year, ti_target, search_span_days=40):
    approx_month, approx_day = (2, 4) if ti_target == 0 else (2, 4)
    center_jd = julian_date(year, approx_month, approx_day, 0, 0)
    lo = center_jd - search_span_days
    hi = center_jd + search_span_days

    def idx_at(jd):
        return tiet_index(jd)

    step = 1.0
    prev = idx_at(lo)
    a = lo
    found_a, found_b = None, None
    t = lo
    while t <= hi:
        cur = idx_at(t)
        if prev != ti_target and cur == ti_target:
            found_a, found_b = t - step, t
            break
        prev = cur
        t += step
    if found_a is None:
        return center_jd

    for _ in range(40):
        mid = (found_a + found_b) / 2.0
        if idx_at(mid) == ti_target:
            found_b = mid
        else:
            found_a = mid
    return found_b


def main():
    parser = argparse.ArgumentParser(
        description="Tính Can Chi (năm/tháng/ngày/giờ) theo tiết khí (tứ trụ / bát tự)."
    )
    parser.add_argument("date", help="Ngày dương lịch, định dạng YYYY-MM-DD")
    parser.add_argument("time", nargs="?", default="12:00",
                         help="Giờ:phút (HH:MM), mặc định 12:00")
    parser.add_argument("--tz", type=float, default=7.0,
                         help="Múi giờ (số giờ lệch UTC), mặc định 7 (Việt Nam)")
    parser.add_argument(
        "--day-boundary",
        choices=("zi", "midnight"),
        default="zi",
        help="Mốc đổi ngày Can Chi: zi=23:00 (mặc định), midnight=00:00",
    )
    args = parser.parse_args()

    y, m, d = (int(x) for x in args.date.split("-"))
    hh, mm = (int(x) for x in args.time.split(":"))

    result = get_ganzhi(
        y, m, d, hh, mm, tz_offset=args.tz, day_boundary=args.day_boundary
    )

    print(f"Thời điểm      : {result['input']}")
    print(f"Đang trong tiết: {result['tiet_khi_hien_tai']}")
    print(f"Năm Can Chi    : {result['nam']}")
    print(f"Tháng Can Chi  : {result['thang']}")
    print(f"Ngày Can Chi   : {result['ngay']}")
    print(f"Giờ Can Chi    : {result['gio']}")


if __name__ == "__main__":
    main()
