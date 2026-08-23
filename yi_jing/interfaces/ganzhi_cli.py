from __future__ import annotations

import argparse
from typing import Sequence

from yi_jing.infrastructure.sexagenary import get_ganzhi


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Tính Can Chi (năm/tháng/ngày/giờ) theo tiết khí (tứ trụ / bát tự)."
    )
    parser.add_argument("date", help="Ngày dương lịch, định dạng YYYY-MM-DD")
    parser.add_argument(
        "time",
        nargs="?",
        default="12:00",
        help="Giờ:phút (HH:MM), mặc định 12:00",
    )
    parser.add_argument(
        "--tz",
        type=float,
        default=7.0,
        help="Múi giờ (số giờ lệch UTC), mặc định 7 (Việt Nam)",
    )
    parser.add_argument(
        "--day-boundary",
        choices=("zi", "midnight"),
        default="zi",
        help="Mốc đổi ngày Can Chi: zi=23:00 (mặc định), midnight=00:00",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        year, month, day = (int(value) for value in args.date.split("-"))
        hour, minute = (int(value) for value in args.time.split(":"))
    except ValueError:
        parser.error("Ngày/giờ không hợp lệ; dùng YYYY-MM-DD và HH:MM")

    try:
        result = get_ganzhi(
            year,
            month,
            day,
            hour,
            minute,
            tz_offset=args.tz,
            day_boundary=args.day_boundary,
        )
    except ValueError as exc:
        parser.error(str(exc))

    print(f"Thời điểm      : {result['input']}")
    print(f"Đang trong tiết: {result['tiet_khi_hien_tai']}")
    print(f"Năm Can Chi    : {result['nam']}")
    print(f"Tháng Can Chi  : {result['thang']}")
    print(f"Ngày Can Chi   : {result['ngay']}")
    print(f"Giờ Can Chi    : {result['gio']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
