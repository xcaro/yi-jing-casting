from calendar_utils import ganzhi_details_for_timestamp, ganzhi_for_timestamp, ganzhi_text
from iching_data import PALACE_ELEMENT, TRIGRAM_HAN, king_wen_number
from six_lines import (
    analyze_table,
    build_table,
    hexagram_info,
    line_yang,
    palace_world_to_shiying,
    transformed_lines,
    void_branches,
)


REPORT_WIDTH = 76


def print_section(title):
    print(title)
    print("-" * REPORT_WIDTH)


def print_hexagram_ascii(lines):
    print("  Tượng quẻ (Thượng → Sơ):")
    for index in reversed(range(6)):
        value = lines[index]
        symbol = "━━━━━━" if line_yang(value) else "━━  ━━"
        moving = "  ○ động" if value == 9 else "  × động" if value == 6 else ""
        print(f"    Hào {index + 1}  {symbol}  {value}{moving}")


def print_report(lines, dt, *, day_boundary="zi", day_clash_policy="strength"):
    cal = ganzhi_for_timestamp(dt, day_boundary=day_boundary)
    cal_details = ganzhi_details_for_timestamp(dt, day_boundary=day_boundary)
    info = hexagram_info(lines)
    changed = transformed_lines(lines)
    changed_info = hexagram_info(changed)
    shi, ying = palace_world_to_shiying(info["rank"])
    table = analyze_table(
        build_table(lines, cal["day"][0], PALACE_ELEMENT[info["palace"]]),
        *cal["day"],
        cal["month"][1],
        policy=day_clash_policy,
    )

    print("=" * REPORT_WIDTH)
    print("KINH DỊCH — TAM TIỀN LỤC HÀO".center(REPORT_WIDTH))
    print("=" * REPORT_WIDTH)

    print_section("CAN CHI")
    print(f"  Thời điểm      : {cal_details['input']}")
    print(f"  Đang trong tiết: {cal_details['tiet_khi_hien_tai']}")
    print(f"  Năm Can Chi    : {cal_details['nam']}")
    print(f"  Tháng Can Chi  : {cal_details['thang']}")
    print(f"  Ngày Can Chi   : {cal_details['ngay']}")
    print(f"  Giờ Can Chi    : {cal_details['gio']}")
    boundary_text = "23:00 (đầu giờ Tý)" if day_boundary == "zi" else "00:00"
    print(f"  Đổi ngày lúc   : {boundary_text}")

    print_section(f"QUẺ CHỦ — {info['name_vi']} ({info['name_han']})")
    print(f"  Quẻ số         : {king_wen_number(info['name_han'])}")
    print(f"  Thượng quái    : {info['upper']} {TRIGRAM_HAN[info['upper']]}")
    print(f"  Hạ quái        : {info['lower']} {TRIGRAM_HAN[info['lower']]}")
    print(f"  Cung           : {info['palace']} ({PALACE_ELEMENT[info['palace']]}) — {info['rank_name']}")
    print(f"  Thế / Ứng      : Hào {shi} / Hào {ying}")
    print_hexagram_ascii(lines)

    print_section(f"QUẺ BIẾN — {changed_info['name_vi']} ({changed_info['name_han']})")
    print(f"  Quẻ số         : {king_wen_number(changed_info['name_han'])}")
    print_hexagram_ascii(changed)

    moving = [index + 1 for index, value in enumerate(lines) if value in (6, 9)]
    print_section("HÀO ĐỘNG")
    print("  " + (", ".join(f"Hào {number}" for number in moving) if moving else "Không có hào động"))

    print_section("LỤC HÀO — SƠ → THƯỢNG")
    print(
        f"{'Hào':<5}{'Giá trị':<9}{'Động':<7}{'Nạp Giáp':<12}"
        f"{'Ngũ hành':<10}{'Lục thân':<13}{'Thế/Ứng':<9}{'Lục thần'}"
    )
    print("-" * REPORT_WIDTH)
    for row in table:
        nap_giap = ganzhi_text(row["stem"], row["branch"])
        print(
            f"{row['hao']:<5}{row['value']:<9}{('Có' if row['dong'] else ''):<7}"
            f"{nap_giap:<12}{row['element']:<10}{row['luc_than']:<13}"
            f"{row['than']:<9}{row['god']}"
        )
        print(f"      Nhật–Nguyệt: {' · '.join(row['status_labels'])}")
    print("-" * REPORT_WIDTH)

    print_section("THỜI LỆNH / NHẬT NGUYỆT")
    print(f"  Nhật thần      : {ganzhi_text(*cal['day'])}")
    print(f"  Nguyệt kiến    : {cal['month'][1]} ({ganzhi_text(*cal['month'])})")
    print(f"  Tuần không     : {void_branches(*cal['day'])}")
    policy_text = {
        "strength": "vượng/tướng hoặc được Nhật trợ",
        "seasonal-only": "chỉ xét vượng/tướng theo tháng",
        "clash-only": "chỉ ghi Nhật xung, không suy nhãn",
    }.get(day_clash_policy, "quy tắc tùy chỉnh qua DayClashPolicy")
    print(f"  Nhật xung      : {policy_text}")
    print("  Vượng suy      : đồng hành=Vượng · tháng sinh=Tướng · sinh tháng=Hưu")
    print("                    khắc tháng=Tù · tháng khắc=Tử")

    print("  Ký hiệu: ○ Lão dương (9, biến âm) · × Lão âm (6, biến dương).")
