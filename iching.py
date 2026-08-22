#!/usr/bin/env python3
import argparse
from datetime import datetime

from report_config import DEFAULT_REPORT_CONFIG_PATH, load_report_sections
from six_lines import cast_line
from report import print_report


def main():
    parser = argparse.ArgumentParser(
        description="Gieo Tam Tiền 3 đồng xu × 6 hào và lập bảng Lục Hào."
    )
    parser.add_argument(
        "--time",
        help="Thời điểm YYYY-MM-DD HH:MM:SS+07:00. Nếu bỏ trống, dùng thời gian hiện tại.",
    )
    parser.add_argument(
        "--day-boundary",
        choices=("zi", "midnight"),
        default="zi",
        help="Mốc đổi ngày Can Chi: zi=23:00 (mặc định), midnight=00:00.",
    )
    parser.add_argument(
        "--day-clash-policy",
        choices=("strength", "seasonal-only", "clash-only"),
        default="strength",
        help=(
            "Cách suy Ám động/Nhật phá từ Nhật xung: strength (mặc định), "
            "seasonal-only hoặc clash-only."
        ),
    )
    parser.add_argument(
        "--config",
        default=str(DEFAULT_REPORT_CONFIG_PATH),
        help="File JSON bật/tắt các section của kết quả report.",
    )
    args = parser.parse_args()
    try:
        report_sections = load_report_sections(args.config)
    except ValueError as exc:
        parser.error(str(exc))
    dt = datetime.fromisoformat(args.time) if args.time else datetime.now().astimezone()

    lines = []
    if report_sections["casting"]:
        print()
        print("GIEO HÀO — SƠ → THƯỢNG")
        print("-" * 76)
    for number in range(1, 7):
        value, coins = cast_line()
        lines.append(value)
        if report_sections["casting"]:
            faces = " ".join("ngửa" if coin else "sấp" for coin in coins)
            moving = "  ● động" if value in (6, 9) else ""
            names = {6: "Lão âm", 7: "Thiếu dương", 8: "Thiếu âm", 9: "Lão dương"}
            print(f"  Hào {number}  {faces:<18} → {value} · {names[value]}{moving}")
    if report_sections["casting"]:
        print("-" * 76)

    print_report(
        lines,
        dt,
        day_boundary=args.day_boundary,
        day_clash_policy=args.day_clash_policy,
        report_sections=report_sections,
    )


if __name__ == "__main__":
    main()
