from calendar_utils import ganzhi_details_for_timestamp, ganzhi_for_timestamp, ganzhi_text
from iching_data import PALACE_ELEMENT, TRIGRAM_HAN, king_wen_number
from report_config import normalize_report_sections
from six_lines import (
    analyze_table,
    build_changed_table,
    build_moving_line_relations,
    build_table,
    hexagram_info,
    line_yang,
    palace_world_to_shiying,
    transformed_lines,
    void_branches,
)


REPORT_WIDTH = 76


def print_section(title):
    print()
    print(title)
    print("-" * REPORT_WIDTH)


def print_hexagram_ascii(lines):
    print("  Tượng quẻ (Thượng → Sơ):")
    for index in reversed(range(6)):
        value = lines[index]
        symbol = "━━━━━━" if line_yang(value) else "━━  ━━"
        moving = "  ○ động" if value == 9 else "  × động" if value == 6 else ""
        print(f"    Hào {index + 1}  {symbol}  {value}{moving}")


def print_hexagram_metadata(info):
    shi, ying = palace_world_to_shiying(info["rank"])
    print(f"  Quẻ số         : {king_wen_number(info['name_han'])}")
    print(f"  Thượng quái    : {info['upper']} {TRIGRAM_HAN[info['upper']]}")
    print(f"  Hạ quái        : {info['lower']} {TRIGRAM_HAN[info['lower']]}")
    print(
        f"  Cung           : {info['palace']} "
        f"({PALACE_ELEMENT[info['palace']]}) — {info['rank_name']}"
    )
    print(f"  Thế / Ứng      : Hào {shi} / Hào {ying}")


def print_six_line_table(title, rows, *, show_statuses=False, show_moving=False):
    print_section(title)
    moving_header = f"{'Động':<7}" if show_moving else ""
    print(
        f"{'Hào':<5}{'Giá trị':<9}{moving_header}{'Nạp Giáp':<12}"
        f"{'Ngũ hành':<10}{'Lục thân':<13}{'Thế/Ứng':<9}{'Lục thần'}"
    )
    print("-" * REPORT_WIDTH)
    for row in rows:
        moving_value = f"{('Có' if row['dong'] else ''):<7}" if show_moving else ""
        nap_giap = ganzhi_text(row["stem"], row["branch"])
        print(
            f"{row['hao']:<5}{row['value']:<9}{moving_value}"
            f"{nap_giap:<12}{row['element']:<10}{row['luc_than']:<13}"
            f"{row['than']:<9}{row['god']}"
        )
        if show_statuses:
            print(f"      Nhật–Nguyệt: {' · '.join(row['status_labels'])}")
    print("-" * REPORT_WIDTH)


def print_line_comparison(primary_rows, changed_rows):
    print_section("ĐỐI CHIẾU HÀO CHỦ → HÀO BIẾN")
    for primary, changed in zip(primary_rows, changed_rows):
        marker = "★ ĐỘNG" if primary["dong"] else "· tĩnh"
        primary_text = (
            f"{ganzhi_text(primary['stem'], primary['branch'])} · "
            f"{primary['element']} · {primary['luc_than']}"
        )
        changed_text = (
            f"{ganzhi_text(changed['stem'], changed['branch'])} · "
            f"{changed['element']} · {changed['luc_than']}"
        )
        print(f"  Hào {primary['hao']} [{marker}]: {primary_text} → {changed_text}")
    print("  ★ chỉ hào Lão âm (6) hoặc Lão dương (9) thực sự phát động.")


def print_moving_line_relations(relations):
    print_section("QUAN HỆ HÀO ĐỘNG → HÀO BIẾN")
    if not relations:
        print("  Không có hào động để phân loại.")
        return
    for relation in relations:
        print(
            f"  Hào {relation['hao']} [{relation['value']}]: "
            f"{relation['from_branch']} ({relation['from_element']}) → "
            f"{relation['to_branch']} ({relation['to_element']})"
        )
        print(f"    {' · '.join(relation['labels'])}")


def print_report(
    lines,
    dt,
    *,
    day_boundary="zi",
    day_clash_policy="strength",
    report_sections=None,
):
    sections = normalize_report_sections(report_sections)
    cal = ganzhi_for_timestamp(dt, day_boundary=day_boundary)
    info = hexagram_info(lines)
    changed = transformed_lines(lines)
    changed_info = hexagram_info(changed)
    primary_table = analyze_table(
        build_table(lines, cal["day"][0], PALACE_ELEMENT[info["palace"]]),
        *cal["day"],
        cal["month"][1],
        policy=day_clash_policy,
    )
    changed_table = build_changed_table(lines, cal["day"][0])
    moving_relations = build_moving_line_relations(
        primary_table, changed_table, *cal["day"], cal["month"][1]
    )

    if sections["header"]:
        print()
        print("=" * REPORT_WIDTH)
        print("KINH DỊCH — TAM TIỀN LỤC HÀO".center(REPORT_WIDTH))
        print("=" * REPORT_WIDTH)

    if sections["ganzhi"]:
        cal_details = ganzhi_details_for_timestamp(dt, day_boundary=day_boundary)
        print_section("CAN CHI")
        print(f"  Thời điểm      : {cal_details['input']}")
        print(f"  Đang trong tiết: {cal_details['tiet_khi_hien_tai']}")
        print(f"  Năm Can Chi    : {cal_details['nam']}")
        print(f"  Tháng Can Chi  : {cal_details['thang']}")
        print(f"  Ngày Can Chi   : {cal_details['ngay']}")
        print(f"  Giờ Can Chi    : {cal_details['gio']}")
        boundary_text = "23:00 (đầu giờ Tý)" if day_boundary == "zi" else "00:00"
        print(f"  Đổi ngày lúc   : {boundary_text}")

    if sections["primary_hexagram"]:
        print_section(f"QUẺ CHỦ — {info['name_vi']} ({info['name_han']})")
        print_hexagram_metadata(info)
        print_hexagram_ascii(lines)

    if sections["changed_hexagram"]:
        print_section(f"QUẺ BIẾN — {changed_info['name_vi']} ({changed_info['name_han']})")
        print_hexagram_metadata(changed_info)
        print_hexagram_ascii(changed)

    moving = [index + 1 for index, value in enumerate(lines) if value in (6, 9)]
    if sections["moving_lines"]:
        print_section("HÀO ĐỘNG")
        print("  " + (", ".join(f"Hào {number}" for number in moving) if moving else "Không có hào động"))

    if sections["primary_lines"]:
        print_six_line_table(
            "LỤC HÀO QUẺ CHỦ — SƠ → THƯỢNG",
            primary_table,
            show_statuses=sections["primary_line_time_statuses"],
            show_moving=True,
        )
    if sections["changed_lines"]:
        print_six_line_table("LỤC HÀO QUẺ BIẾN — SƠ → THƯỢNG", changed_table)
        print("  Lục thân quẻ biến được tính theo ngũ hành cung quẻ chủ: "
              f"{PALACE_ELEMENT[info['palace']]}.")
    if sections["line_comparison"]:
        print_line_comparison(primary_table, changed_table)
    if sections["moving_line_relations"]:
        print_moving_line_relations(moving_relations)

    if sections["time_influences"]:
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

    if sections["legend"]:
        print()
        print("  Ký hiệu: ○ Lão dương (9, biến âm) · × Lão âm (6, biến dương).")
