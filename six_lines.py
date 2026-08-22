from __future__ import annotations

import secrets
from dataclasses import dataclass

from iching_data import (
    ADVANCING_BRANCH,
    BRANCHES,
    BRANCH_CLASH,
    BRANCH_COMBINE,
    BRANCH_ELEMENT,
    BRANCH_INDEX,
    ELEMENT_ABSOLUTE_BRANCH,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    ELEMENT_TOMB_BRANCH,
    NAJIA_BRANCHES,
    NAJIA_STEMS,
    PALACE_ELEMENT,
    PALACE_MAP,
    RETREATING_BRANCH,
    SEASONAL_STATE_RULES,
    SIX_GODS_BY_STEM,
    SIX_GODS_ORDER,
    STEMS,
)


@dataclass(frozen=True)
class DayClashPolicy:
    """Quy tắc suy ra Ám động/Nhật phá từ Nhật xung của một hào tĩnh."""

    classify: bool = True
    strong_seasonal_states: tuple[str, ...] = ("Vượng", "Tướng")
    day_support_counts: bool = True


DAY_CLASH_POLICIES = {
    # Vượng/tướng hoặc được Nhật thần sinh/trợ thì là ứng viên Ám động.
    "strength": DayClashPolicy(),
    # Cách xét hẹp: chỉ căn cứ vượng/tướng theo Nguyệt kiến.
    "seasonal-only": DayClashPolicy(day_support_counts=False),
    # Chỉ ghi dữ kiện Nhật xung, không suy ra nhãn theo trường phái.
    "clash-only": DayClashPolicy(classify=False),
}


def cast_line():
    coins = [secrets.randbelow(2) for _ in range(3)]
    return 6 + sum(coins), coins


def line_yang(value):
    return value in (7, 9)


def bits_from_lines(lines):
    bits = 0
    for i, value in enumerate(lines):
        if line_yang(value):
            bits |= 1 << i
    return bits


def hexagram_info(lines):
    return PALACE_MAP[bits_from_lines(lines)]


def transformed_lines(lines):
    return [7 if value == 6 else 8 if value == 9 else value for value in lines]


def palace_world_to_shiying(rank):
    return {
        1: (6, 3), 2: (1, 4), 3: (2, 5), 4: (3, 6),
        5: (4, 1), 6: (5, 2), 7: (4, 1), 8: (3, 6),
    }[rank]


def six_relations(palace_element, line_element):
    if line_element == palace_element:
        return "Huynh đệ"
    if ELEMENT_GENERATES[palace_element] == line_element:
        return "Tử tôn"
    if ELEMENT_GENERATES[line_element] == palace_element:
        return "Phụ mẫu"
    if ELEMENT_CONTROLS[palace_element] == line_element:
        return "Thê tài"
    if ELEMENT_CONTROLS[line_element] == palace_element:
        return "Quan quỷ"
    raise RuntimeError("Không xác định được Lục thân")


def six_gods(day_stem):
    start = SIX_GODS_ORDER.index(SIX_GODS_BY_STEM[day_stem])
    return [SIX_GODS_ORDER[(start + i) % 6] for i in range(6)]


def void_branches(day_stem, day_branch):
    stem_idx = STEMS.index(day_stem)
    branch_idx = BRANCH_INDEX[day_branch]
    xun_start_branch = (branch_idx - stem_idx) % 12
    return f"{BRANCHES[(xun_start_branch + 10) % 12]}, {BRANCHES[(xun_start_branch + 11) % 12]}"


def void_branch_set(day_stem, day_branch):
    return frozenset(void_branches(day_stem, day_branch).split(", "))


def element_relation(source_element, line_element):
    """Quan hệ của một hành nguồn (Nhật/Nguyệt) đối với hành của hào."""
    if source_element == line_element:
        return "same"
    if ELEMENT_GENERATES[source_element] == line_element:
        return "source_generates_line"
    if ELEMENT_GENERATES[line_element] == source_element:
        return "line_generates_source"
    if ELEMENT_CONTROLS[source_element] == line_element:
        return "source_controls_line"
    if ELEMENT_CONTROLS[line_element] == source_element:
        return "line_controls_source"
    raise RuntimeError("Không xác định được quan hệ ngũ hành")


def seasonal_state(month_branch, line_element):
    relation = element_relation(BRANCH_ELEMENT[month_branch], line_element)
    return SEASONAL_STATE_RULES[relation]


def influence_relation(line_branch, influence_branch):
    """Quan hệ một hào với Nhật thần hoặc Nguyệt kiến."""
    if line_branch == influence_branch:
        return "lam"
    return {
        "same": "dong_hanh",
        "source_generates_line": "sinh",
        "line_generates_source": "sinh_xuat",
        "source_controls_line": "bi_khac",
        "line_controls_source": "khac",
    }[element_relation(BRANCH_ELEMENT[influence_branch], BRANCH_ELEMENT[line_branch])]


def _relation_label(relation, influence):
    labels = {
        "month": {
            "lam": "Lâm Nguyệt kiến", "dong_hanh": "Đồng hành Nguyệt",
            "sinh": "Nguyệt sinh", "bi_khac": "Nguyệt khắc",
            "sinh_xuat": "Sinh Nguyệt", "khac": "Khắc Nguyệt",
        },
        "day": {
            "lam": "Lâm Nhật thần", "dong_hanh": "Đồng hành Nhật",
            "sinh": "Nhật sinh", "bi_khac": "Nhật khắc",
            "sinh_xuat": "Sinh Nhật", "khac": "Khắc Nhật",
        },
    }
    return labels[influence][relation]


def resolve_day_clash_policy(policy):
    if isinstance(policy, DayClashPolicy):
        return policy
    try:
        return DAY_CLASH_POLICIES[policy]
    except (KeyError, TypeError) as exc:
        choices = ", ".join(DAY_CLASH_POLICIES)
        raise ValueError(f"day_clash_policy phải là một trong: {choices}") from exc


def analyze_line(row, day_stem, day_branch, month_branch, *, policy="strength"):
    """Bổ sung trạng thái Nhật–Nguyệt và Tuần không cho một dòng hào."""
    policy = resolve_day_clash_policy(policy)
    branch = row["branch"]
    month_relation = influence_relation(branch, month_branch)
    day_relation = influence_relation(branch, day_branch)
    state = seasonal_state(month_branch, row["element"])
    empty = branch in void_branch_set(day_stem, day_branch)
    month_break = BRANCH_CLASH[month_branch] == branch
    day_clash = BRANCH_CLASH[day_branch] == branch
    month_combine = BRANCH_COMBINE[month_branch] == branch
    day_combine = BRANCH_COMBINE[day_branch] == branch

    hidden_moving = False
    day_break = False
    if day_clash and not row["dong"] and policy.classify:
        day_supported = day_relation in ("sinh", "dong_hanh")
        strong = state in policy.strong_seasonal_states
        hidden_moving = strong or (policy.day_support_counts and day_supported)
        day_break = not hidden_moving

    labels = [
        _relation_label(month_relation, "month"),
        _relation_label(day_relation, "day"),
        state,
    ]
    if month_combine:
        labels.append("Nguyệt hợp")
    if day_combine:
        labels.append("Nhật hợp")
    if month_break:
        labels.append("Nguyệt phá")
    if day_clash:
        labels.append("Nhật xung")
    if hidden_moving:
        labels.append("Ám động")
    if day_break:
        labels.append("Nhật phá")
    if empty:
        labels.append("Tuần không")
    if empty and (day_clash or month_break):
        labels.append("Xung không")
    if empty and (day_combine or month_combine):
        labels.append("Hợp không")

    return {
        **row,
        "seasonal_state": state,
        "month_relation": month_relation,
        "day_relation": day_relation,
        "nguyet_hop": month_combine,
        "nhat_hop": day_combine,
        "tuan_khong": empty,
        "nguyet_pha": month_break,
        "nhat_xung": day_clash,
        "am_dong": hidden_moving,
        "nhat_pha": day_break,
        "xung_khong": empty and (day_clash or month_break),
        "hop_khong": empty and (day_combine or month_combine),
        "status_labels": labels,
    }


def analyze_table(rows, day_stem, day_branch, month_branch, *, policy="strength"):
    return [
        analyze_line(
            row, day_stem, day_branch, month_branch, policy=policy
        )
        for row in rows
    ]


def build_table(lines, day_stem, palace_element):
    info = hexagram_info(lines)
    gods = six_gods(day_stem)
    shi, ying = palace_world_to_shiying(info["rank"])
    lower_branches = NAJIA_BRANCHES[info["lower"]][:3]
    upper_branches = NAJIA_BRANCHES[info["upper"]][3:]
    lower_stem, _ = NAJIA_STEMS[info["lower"]]
    _, upper_stem = NAJIA_STEMS[info["upper"]]

    rows = []
    for i, (branch, stem) in enumerate(
        zip(lower_branches + upper_branches, [lower_stem] * 3 + [upper_stem] * 3)
    ):
        element = BRANCH_ELEMENT[branch]
        relation = six_relations(palace_element, element)
        rows.append({
            "hao": i + 1, "value": lines[i], "dong": lines[i] in (6, 9),
            "branch": branch, "stem": stem, "element": element,
            "luc_than": relation,
            "than": "Thế" if shi == i + 1 else "Ứng" if ying == i + 1 else "",
            "god": gods[i],
        })
    return rows


def build_changed_table(primary_lines, day_stem):
    """Lập bảng quẻ biến, nhưng giữ cung quẻ chủ làm chuẩn tính Lục thân."""
    primary_info = hexagram_info(primary_lines)
    primary_palace_element = PALACE_ELEMENT[primary_info["palace"]]
    return build_table(
        transformed_lines(primary_lines), day_stem, primary_palace_element
    )


def classify_moving_line_relation(
    primary_row, changed_row, month_branch, empty_branches
):
    """Phân loại một cặp hào động chủ → hào biến theo bảng P1.3."""
    if not primary_row["dong"]:
        raise ValueError("Chỉ phân loại quan hệ biến hóa cho hào thực sự động")
    if primary_row["hao"] != changed_row["hao"]:
        raise ValueError("Hào chủ và hào biến phải ở cùng vị trí")

    original_branch = primary_row["branch"]
    changed_branch = changed_row["branch"]
    original_element = primary_row["element"]
    changed_element = changed_row["element"]
    flags = {
        "hoi_dau_sinh": False,
        "hoi_dau_khac": False,
        "hoa_dong_hanh": False,
        "sinh_xuat": False,
        "khac_xuat": False,
        "hoa_tien": False,
        "hoa_thoai": False,
        "hoa_hop": False,
        "hoa_xung": False,
        "hoa_khong": False,
        "hoa_pha": False,
        "hoa_mo": False,
        "hoa_tuyet": False,
        "phuc_ngam": False,
        "phan_ngam": False,
    }
    labels = []

    if changed_element == original_element:
        flags["hoa_dong_hanh"] = True
        labels.append("Hóa đồng hành")
    elif ELEMENT_GENERATES[changed_element] == original_element:
        flags["hoi_dau_sinh"] = True
        labels.append("Hồi đầu sinh")
    elif ELEMENT_CONTROLS[changed_element] == original_element:
        flags["hoi_dau_khac"] = True
        labels.append("Hồi đầu khắc")
    elif ELEMENT_GENERATES[original_element] == changed_element:
        flags["sinh_xuat"] = True
        labels.append("Sinh xuất (hóa tiết khí)")
    elif ELEMENT_CONTROLS[original_element] == changed_element:
        flags["khac_xuat"] = True
        labels.append("Khắc xuất")

    if ADVANCING_BRANCH.get(original_branch) == changed_branch:
        flags["hoa_tien"] = True
        labels.append("Hóa tiến thần")
    if RETREATING_BRANCH.get(original_branch) == changed_branch:
        flags["hoa_thoai"] = True
        labels.append("Hóa thoái thần")
    if BRANCH_COMBINE[original_branch] == changed_branch:
        flags["hoa_hop"] = True
        labels.append("Hóa hợp")
    if BRANCH_CLASH[original_branch] == changed_branch:
        flags["hoa_xung"] = True
        flags["phan_ngam"] = True
        labels.extend(("Hóa xung", "Phản ngâm"))
    if original_branch == changed_branch:
        flags["phuc_ngam"] = True
        labels.append("Phục ngâm")
    if changed_branch in empty_branches:
        flags["hoa_khong"] = True
        labels.append("Hóa không")
    if BRANCH_CLASH[month_branch] == changed_branch:
        flags["hoa_pha"] = True
        labels.append("Hóa phá")
    if ELEMENT_TOMB_BRANCH[original_element] == changed_branch:
        flags["hoa_mo"] = True
        labels.append("Hóa mộ")
    if ELEMENT_ABSOLUTE_BRANCH[original_element] == changed_branch:
        flags["hoa_tuyet"] = True
        labels.append("Hóa tuyệt")

    return {
        "hao": primary_row["hao"],
        "value": primary_row["value"],
        "from_branch": original_branch,
        "to_branch": changed_branch,
        "from_element": original_element,
        "to_element": changed_element,
        **flags,
        "labels": labels,
    }


def build_moving_line_relations(
    primary_rows, changed_rows, day_stem, day_branch, month_branch
):
    """Tính P1.3 cho mọi hào thực sự động, theo thứ tự Sơ → Thượng."""
    if len(primary_rows) != len(changed_rows):
        raise ValueError("Bảng hào chủ và hào biến phải có cùng số dòng")
    empty_branches = void_branch_set(day_stem, day_branch)
    return [
        classify_moving_line_relation(
            primary, changed, month_branch, empty_branches
        )
        for primary, changed in zip(primary_rows, changed_rows)
        if primary["dong"]
    ]
