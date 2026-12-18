from __future__ import annotations

import argparse
from typing import Sequence

from yi_jing.infrastructure.sexagenary import get_ganzhi
from yi_jing.interfaces.timestamps import parse_timestamp


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Tính Can Chi (năm/tháng/ngày/giờ) theo tiết khí (tứ trụ / bát tự)."
    )
    parser.add_argument("date", help="Ngày dương lịch, định dạng YYYY-MM-DD")
    parser.add_argument(
        "time",
        nargs="?",
        default="12:00",
        help="Giờ địa phương HH:MM hoặc HH:MM:SS[.ffffff], mặc định 12:00",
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
        local = parse_timestamp(f"{args.date} {args.time}")
    except ValueError:
        parser.error("Ngày/giờ không hợp lệ. Dùng YYYY-MM-DD và HH:MM hoặc HH:MM:SS[.ffffff]")
    if local.tzinfo is not None:
        parser.error("Chỉ nhập độ lệch UTC qua --tz")

    try:
        result = get_ganzhi(
            local.year,
            local.month,
            local.day,
            local.hour,
            local.minute,
            second=local.second,
            microsecond=local.microsecond,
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
