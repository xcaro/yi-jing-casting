from __future__ import annotations

import secrets

from iching_data import (
    BRANCHES,
    BRANCH_ELEMENT,
    BRANCH_INDEX,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    NAJIA_BRANCHES,
    NAJIA_STEMS,
    PALACE_MAP,
    SIX_GODS_BY_STEM,
    SIX_GODS_ORDER,
    STEMS,
)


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
