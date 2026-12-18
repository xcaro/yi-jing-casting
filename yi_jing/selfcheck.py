"""Independent cross-check runner for the production rule engine.

The oracle intentionally duplicates domain calculations. When a documented
rule changes, update ``RULES.md``, production rules, and the independent
``selfcheck_reference``/oracle together; never import production rule tables
here merely to reduce duplication.
"""

from __future__ import annotations

import itertools
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from math import comb

from yi_jing.application.reading import ReadingBuilder
from yi_jing.domain.models import Hexagram
from yi_jing.infrastructure.calendar import SwissEphemerisCalendarProvider
from yi_jing.domain.probability import casting_statistics
from yi_jing.selfcheck_reference import (
    ABSOLUTE,
    ADVANCE,
    BREAK,
    BRANCH_ELEMENT,
    CLASH,
    COMBINE,
    CONTROLS,
    DAY_BRANCH,
    EMPTY_BRANCHES,
    GENERATES,
    HARM,
    METADATA_BY_BITS,
    MONTH_BRANCH,
    NAJIA_BRANCHES,
    NAJIA_STEMS,
    PALACE_ELEMENTS,
    RETREAT,
    PUNISHMENT_GROUPS,
    SELF_PUNISHMENT,
    SIX_RELATIONS_ORDER,
    SIX_GODS,
    THREE_HARMONY,
    TOMB,
)


REFERENCE_TIME = datetime(
    2026, 8, 22, 12, 0, 0, tzinfo=timezone(timedelta(hours=7))
)
MAX_REPORTED_FAILURES = 50


@dataclass(frozen=True, slots=True)
class SelfCheckResult:
    calendar_passed: int
    probability_passed: int
    metadata_passed: int
    stable_readings_passed: int
    cast_combinations_passed: int
    failure_count: int
    failures: tuple[str, ...]

    @property
    def success(self) -> bool:
        return self.failure_count == 0


class _Recorder:
    def __init__(self) -> None:
        self.count = 0
        self.messages: list[str] = []

    def equal(self, case: str, field: str, actual, expected) -> bool:
        if actual == expected:
            return True
        self.count += 1
        if len(self.messages) < MAX_REPORTED_FAILURES:
            self.messages.append(
                f"{case}: {field}: expected={expected!r}, actual={actual!r}"
            )
        return False


def _element_relation(source: str, target: str) -> str:
    if source == target:
        return "same"
    if GENERATES[source] == target:
        return "source_generates_line"
    if GENERATES[target] == source:
        return "line_generates_source"
    if CONTROLS[source] == target:
        return "source_controls_line"
    return "line_controls_source"


def _six_relation(palace_element: str, line_element: str) -> str:
    relation = _element_relation(palace_element, line_element)
    return {
        "same": "Huynh đệ",
        "source_generates_line": "Tử tôn",
        "line_generates_source": "Phụ mẫu",
        "source_controls_line": "Thê tài",
        "line_controls_source": "Quan quỷ",
    }[relation]


def _influence_relation(line_branch: str, source_branch: str) -> str:
    if line_branch == source_branch:
        return "lam"
    return {
        "same": "dong_hanh",
        "source_generates_line": "sinh",
        "line_generates_source": "sinh_xuat",
        "source_controls_line": "bi_khac",
        "line_controls_source": "khac",
    }[_element_relation(BRANCH_ELEMENT[source_branch], BRANCH_ELEMENT[line_branch])]


def _status(branch: str, *, moving: bool, classify_day_clash: bool = True) -> dict:
    month_relation = _influence_relation(branch, MONTH_BRANCH)
    day_relation = _influence_relation(branch, DAY_BRANCH)
    state = {
        "same": "Vượng",
        "source_generates_line": "Tướng",
        "line_generates_source": "Hưu",
        "line_controls_source": "Tù",
        "source_controls_line": "Tử",
    }[_element_relation(BRANCH_ELEMENT[MONTH_BRANCH], BRANCH_ELEMENT[branch])]
    month_combine = COMBINE[MONTH_BRANCH] == branch
    day_combine = COMBINE[DAY_BRANCH] == branch
    empty = branch in EMPTY_BRANCHES
    month_break = CLASH[MONTH_BRANCH] == branch
    day_clash = CLASH[DAY_BRANCH] == branch
    hidden_moving = classify_day_clash and day_clash and not moving and (
        state in ("Vượng", "Tướng") or day_relation in ("sinh", "dong_hanh")
    )
    day_break = classify_day_clash and day_clash and not moving and not hidden_moving
    labels = [
        {
            "lam": "Lâm Nguyệt kiến",
            "dong_hanh": "Đồng hành Nguyệt",
            "sinh": "Nguyệt sinh",
            "bi_khac": "Nguyệt khắc",
            "sinh_xuat": "Sinh Nguyệt",
            "khac": "Khắc Nguyệt",
        }[month_relation],
        {
            "lam": "Lâm Nhật thần",
            "dong_hanh": "Đồng hành Nhật",
            "sinh": "Nhật sinh",
            "bi_khac": "Nhật khắc",
            "sinh_xuat": "Sinh Nhật",
            "khac": "Khắc Nhật",
        }[day_relation],
        state,
    ]
    for condition, label in (
        (month_combine, "Nguyệt hợp"),
        (day_combine, "Nhật hợp"),
        (month_break, "Nguyệt phá"),
        (day_clash, "Nhật xung"),
        (hidden_moving, "Ám động"),
        (day_break, "Nhật phá"),
        (empty, "Tuần không"),
        (empty and (day_clash or month_break), "Xung không"),
        (empty and (day_combine or month_combine), "Hợp không"),
    ):
        if condition:
            labels.append(label)
    return {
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


def _rows(bits: int, values: tuple[int, ...], reference_element: str) -> list[dict]:
    metadata = METADATA_BY_BITS[bits]
    lower, upper = metadata["lower"], metadata["upper"]
    branches = NAJIA_BRANCHES[lower][:3] + NAJIA_BRANCHES[upper][3:]
    stems = (NAJIA_STEMS[lower][0],) * 3 + (NAJIA_STEMS[upper][1],) * 3
    result = []
    for position, (value, branch, stem, god) in enumerate(
        zip(values, branches, stems, SIX_GODS), 1
    ):
        element = BRANCH_ELEMENT[branch]
        role = (
            "Thế"
            if metadata["shi"] == position
            else "Ứng"
            if metadata["ying"] == position
            else ""
        )
        result.append(
            {
                "hao": position,
                "value": value,
                "dong": value in (6, 9),
                "branch": branch,
                "stem": stem,
                "element": element,
                "luc_than": _six_relation(reference_element, element),
                "than": role,
                "god": god,
            }
        )
    return result


def _moving_relation(primary: dict, changed: dict) -> dict:
    original_branch, changed_branch = primary["branch"], changed["branch"]
    original_element, changed_element = primary["element"], changed["element"]
    flags = {name: False for name in (
        "hoi_dau_sinh", "hoi_dau_khac", "hoa_dong_hanh", "sinh_xuat",
        "khac_xuat", "hoa_tien", "hoa_thoai", "hoa_hop", "hoa_xung",
        "hoa_khong", "hoa_pha", "hoa_mo", "hoa_tuyet", "phuc_ngam",
        "phan_ngam",
    )}
    labels = []
    if changed_element == original_element:
        flags["hoa_dong_hanh"] = True; labels.append("Hóa đồng hành")
    elif GENERATES[changed_element] == original_element:
        flags["hoi_dau_sinh"] = True; labels.append("Hồi đầu sinh")
    elif CONTROLS[changed_element] == original_element:
        flags["hoi_dau_khac"] = True; labels.append("Hồi đầu khắc")
    elif GENERATES[original_element] == changed_element:
        flags["sinh_xuat"] = True; labels.append("Sinh xuất (hóa tiết khí)")
    else:
        flags["khac_xuat"] = True; labels.append("Khắc xuất")
    if ADVANCE.get(original_branch) == changed_branch:
        flags["hoa_tien"] = True; labels.append("Hóa tiến thần")
    if RETREAT.get(original_branch) == changed_branch:
        flags["hoa_thoai"] = True; labels.append("Hóa thoái thần")
    if COMBINE[original_branch] == changed_branch:
        flags["hoa_hop"] = True; labels.append("Hóa hợp")
    if CLASH[original_branch] == changed_branch:
        flags["hoa_xung"] = flags["phan_ngam"] = True
        labels.extend(("Hóa xung", "Phản ngâm"))
    if original_branch == changed_branch:
        flags["phuc_ngam"] = True; labels.append("Phục ngâm")
    if changed_branch in EMPTY_BRANCHES:
        flags["hoa_khong"] = True; labels.append("Hóa không")
    if CLASH[MONTH_BRANCH] == changed_branch:
        flags["hoa_pha"] = True; labels.append("Hóa phá")
    if TOMB[original_element] == changed_branch:
        flags["hoa_mo"] = True; labels.append("Hóa mộ")
    if ABSOLUTE[original_element] == changed_branch:
        flags["hoa_tuyet"] = True; labels.append("Hóa tuyệt")
    return {
        "hao": primary["hao"],
        "value": primary["value"],
        "from_branch": original_branch,
        "to_branch": changed_branch,
        "from_element": original_element,
        "to_element": changed_element,
        **flags,
        "labels": labels,
    }


def _branch_ref(row: dict, source: str, *, hidden_moving: bool = False) -> dict:
    return {
        "source": source,
        "position": row["hao"],
        "branch": row["branch"],
        "moving": row["dong"],
        "hidden_moving": hidden_moving,
    }


def _branch_pair(first: dict, second: dict) -> dict | None:
    flags = {
        "six_combine": COMBINE[first["branch"]] == second["branch"],
        "six_clash": CLASH[first["branch"]] == second["branch"],
        "three_punishment": (
            first["branch"] != second["branch"]
            and any(
                {first["branch"], second["branch"]}.issubset(group)
                for group in PUNISHMENT_GROUPS
            )
        ),
        "self_punishment": (
            first["branch"] == second["branch"]
            and first["branch"] in SELF_PUNISHMENT
            and first["position"] != second["position"]
        ),
        "harm": HARM[first["branch"]] == second["branch"],
        "branch_break": BREAK[first["branch"]] == second["branch"],
    }
    labels = [
        label
        for flag, label in (
            ("six_combine", "Lục hợp"),
            ("six_clash", "Lục xung"),
            ("three_punishment", "Tam hình"),
            ("self_punishment", "Tự hình"),
            ("harm", "Tương hại"),
            ("branch_break", "Tương phá"),
        )
        if flags[flag]
    ]
    if not labels:
        return None
    return {"first": first, "second": second, **flags, "labels": labels}


def _branch_pairs(pairs) -> list[dict]:
    return [relation for pair in pairs if (relation := _branch_pair(*pair)) is not None]


def _three_harmonies(primary_refs: list[dict], changed_refs: list[dict]) -> list[dict]:
    results = []
    for element, branches in THREE_HARMONY.items():
        members = [ref for ref in primary_refs if ref["branch"] in branches]
        present = tuple(
            branch for branch in branches if any(ref["branch"] == branch for ref in members)
        )
        missing = tuple(branch for branch in branches if branch not in present)
        if len(present) < 2:
            continue
        active_branches = {
            ref["branch"]
            for ref in members
            if ref["moving"] or ref["hidden_moving"]
        }
        if not missing and len(active_branches) >= 2:
            formed = True
            rule = (
                "three-primary-moving"
                if len(active_branches) >= 3
                else "two-primary-moving-one-static"
            )
        elif missing:
            formed = False
            rule = "missing-one-branch"
        else:
            formed = False
            rule = "insufficient-active-lines"
        results.append(
            {
                "element": element,
                "branches": branches,
                "members": members,
                "present_branches": present,
                "missing_branches": missing,
                "scope": "primary",
                "formed": formed,
                "formation_rule": rule,
            }
        )

    for positions, scope in (((1, 3), "inner-transformation"), ((4, 6), "outer-transformation")):
        if not all(primary_refs[position - 1]["moving"] for position in positions):
            continue
        candidates = [
            ref for ref in (*primary_refs, *changed_refs) if ref["position"] in positions
        ]
        for element, branches in THREE_HARMONY.items():
            members = [ref for ref in candidates if ref["branch"] in branches]
            present = tuple(
                branch for branch in branches if any(ref["branch"] == branch for ref in members)
            )
            if set(present) == set(branches):
                results.append(
                    {
                        "element": element,
                        "branches": branches,
                        "members": members,
                        "present_branches": present,
                        "missing_branches": (),
                        "scope": scope,
                        "formed": True,
                        "formation_rule": scope,
                    }
                )
    return results


def _branch_relations(primary: list[dict], changed: list[dict]) -> dict:
    primary_refs = [
        _branch_ref(
            row,
            "primary",
            hidden_moving=_status(row["branch"], moving=row["dong"])["am_dong"],
        )
        for row in primary
    ]
    changed_refs = [_branch_ref(row, "changed") for row in changed]
    for ref, source in zip(changed_refs, primary):
        ref["moving"] = source["dong"]
    corresponding = [(primary_refs[index], primary_refs[index + 3]) for index in range(3)]
    return {
        "primary_pairs": _branch_pairs(itertools.combinations(primary_refs, 2)),
        "primary_changed_pairs": _branch_pairs(
            (primary_refs[index], changed_refs[index])
            for index in range(6)
            if primary_refs[index]["moving"]
        ),
        "changed_pairs": [],
        "three_harmonies": _three_harmonies(primary_refs, changed_refs),
        "six_combine_hexagram": all(
            COMBINE[first["branch"]] == second["branch"]
            for first, second in corresponding
        ),
        "six_clash_hexagram": all(
            CLASH[first["branch"]] == second["branch"]
            for first, second in corresponding
        ),
        "changed_pairs_evaluated": False,
        "count_hidden_moving": True,
    }


def _hidden_spirits(primary: list[dict], primary_metadata: dict) -> tuple[list[str], list[dict]]:
    present = {row["luc_than"] for row in primary}
    missing = [relation for relation in SIX_RELATIONS_ORDER if relation not in present]
    pure_bits = next(
        bits
        for bits, metadata in METADATA_BY_BITS.items()
        if metadata["palace"] == primary_metadata["palace"] and metadata["rank"] == 1
    )
    pure_values = tuple(7 if pure_bits & (1 << index) else 8 for index in range(6))
    pure_rows = _rows(pure_bits, pure_values, primary_metadata["palace_element"])
    relation_labels = {
        "source_generates_line": ("flying_generates_hidden", "Phi sinh Phục"),
        "line_generates_source": ("hidden_generates_flying", "Phục sinh Phi"),
        "source_controls_line": ("flying_controls_hidden", "Phi khắc Phục"),
        "line_controls_source": ("hidden_controls_flying", "Phục khắc Phi"),
    }
    spirits = []
    for missing_relation in missing:
        hidden = dict(next(row for row in pure_rows if row["luc_than"] == missing_relation))
        hidden["than"] = ""
        flying = primary[hidden["hao"] - 1]
        relation, label = relation_labels[
            _element_relation(flying["element"], hidden["element"])
        ]
        spirits.append(
            {
                "hidden_row": hidden,
                "hidden_status": _status(
                    hidden["branch"], moving=False, classify_day_clash=False
                ),
                "flying_row": flying,
                "flying_status": _status(flying["branch"], moving=flying["dong"]),
                "relation": relation,
                "relation_label": label,
            }
        )
    return missing, spirits


def _bits(values: tuple[int, ...]) -> int:
    return sum(1 << index for index, value in enumerate(values) if value in (7, 9))


def _changed(values: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(7 if value == 6 else 8 if value == 9 else value for value in values)


def _normalized(values) -> tuple[int, ...]:
    return tuple(7 if value in (7, 9, True) else 8 for value in values)


def _trigram_relation(source: str, target: str) -> dict:
    source_element = PALACE_ELEMENTS[source]
    target_element = PALACE_ELEMENTS[target]
    relation = _element_relation(source_element, target_element).replace(
        "line", "target"
    )
    labels = {
        "same": "Đồng hành",
        "source_generates_target": f"{source} sinh {target}",
        "target_generates_source": f"{target} sinh {source}",
        "source_controls_target": f"{source} khắc {target}",
        "target_controls_source": f"{target} khắc {source}",
    }
    return {
        "source_trigram": source,
        "target_trigram": target,
        "source_element": source_element,
        "target_element": target_element,
        "relation": relation,
        "label": labels[relation],
    }


def _expected_structure(kind: str, values, changed_position=None) -> dict:
    normalized = _normalized(values)
    metadata = METADATA_BY_BITS[_bits(normalized)]
    return {
        "kind": kind,
        "values": normalized,
        "metadata": metadata,
        "lower_to_upper": _trigram_relation(metadata["lower"], metadata["upper"]),
        "upper_to_lower": _trigram_relation(metadata["upper"], metadata["lower"]),
        "changed_position": changed_position,
    }


def _expected_structural_analysis(values: tuple[int, ...]) -> dict:
    polarities = tuple(value in (7, 9) for value in values)
    normalized = _normalized(values)
    mutual = _normalized(
        (
            polarities[1],
            polarities[2],
            polarities[3],
            polarities[2],
            polarities[3],
            polarities[4],
        )
    )
    reversed_values = tuple(reversed(normalized))
    opposite = tuple(8 if value == 7 else 7 for value in normalized)
    single_changes = []
    for position, value in enumerate(values, 1):
        if value not in (6, 9):
            continue
        changed_values = list(normalized)
        changed_values[position - 1] = 8 if normalized[position - 1] == 7 else 7
        single_changes.append(
            _expected_structure("single-line", changed_values, position)
        )
    return {
        "primary": _expected_structure("primary", normalized),
        "mutual": _expected_structure("mutual", mutual),
        "reversed": _expected_structure("reversed", reversed_values),
        "opposite": _expected_structure("opposite", opposite),
        "single_line_changes": single_changes,
    }


def _structural_item_snapshot(item) -> dict:
    return {
        "kind": item.kind,
        "values": item.hexagram.values,
        "metadata": asdict(item.metadata),
        "lower_to_upper": asdict(item.lower_to_upper),
        "upper_to_lower": asdict(item.upper_to_lower),
        "changed_position": item.changed_position,
    }


def _structural_analysis_snapshot(analysis) -> dict:
    return {
        "primary": _structural_item_snapshot(analysis.primary),
        "mutual": _structural_item_snapshot(analysis.mutual),
        "reversed": _structural_item_snapshot(analysis.reversed),
        "opposite": _structural_item_snapshot(analysis.opposite),
        "single_line_changes": [
            _structural_item_snapshot(item) for item in analysis.single_line_changes
        ],
    }


def _row_snapshot(row) -> dict:
    return {
        "hao": row.position,
        "value": int(row.value),
        "dong": row.is_moving,
        "branch": row.branch,
        "stem": row.stem,
        "element": row.element,
        "luc_than": row.six_relation,
        "than": row.role,
        "god": row.god,
    }


def _status_snapshot(status) -> dict:
    return {
        "seasonal_state": status.seasonal_state,
        "month_relation": status.month_relation,
        "day_relation": status.day_relation,
        "nguyet_hop": status.month_combine,
        "nhat_hop": status.day_combine,
        "tuan_khong": status.empty,
        "nguyet_pha": status.month_break,
        "nhat_xung": status.day_clash,
        "am_dong": status.hidden_moving,
        "nhat_pha": status.day_break,
        "xung_khong": status.clash_empty,
        "hop_khong": status.combine_empty,
        "status_labels": list(status.labels),
    }


def _relation_snapshot(relation) -> dict:
    return {
        "hao": relation.position,
        "value": int(relation.value),
        "from_branch": relation.from_branch,
        "to_branch": relation.to_branch,
        "from_element": relation.from_element,
        "to_element": relation.to_element,
        "hoi_dau_sinh": relation.hoi_dau_sinh,
        "hoi_dau_khac": relation.hoi_dau_khac,
        "hoa_dong_hanh": relation.hoa_dong_hanh,
        "sinh_xuat": relation.sinh_xuat,
        "khac_xuat": relation.khac_xuat,
        "hoa_tien": relation.hoa_tien,
        "hoa_thoai": relation.hoa_thoai,
        "hoa_hop": relation.hoa_hop,
        "hoa_xung": relation.hoa_xung,
        "hoa_khong": relation.hoa_khong,
        "hoa_pha": relation.hoa_pha,
        "hoa_mo": relation.hoa_mo,
        "hoa_tuyet": relation.hoa_tuyet,
        "phuc_ngam": relation.phuc_ngam,
        "phan_ngam": relation.phan_ngam,
        "labels": list(relation.labels),
    }


def _branch_ref_snapshot(ref) -> dict:
    return {
        "source": ref.source,
        "position": ref.position,
        "branch": ref.branch,
        "moving": ref.moving,
        "hidden_moving": ref.hidden_moving,
    }


def _branch_pair_snapshot(relation) -> dict:
    return {
        "first": _branch_ref_snapshot(relation.first),
        "second": _branch_ref_snapshot(relation.second),
        "six_combine": relation.six_combine,
        "six_clash": relation.six_clash,
        "three_punishment": relation.three_punishment,
        "self_punishment": relation.self_punishment,
        "harm": relation.harm,
        "branch_break": relation.branch_break,
        "labels": list(relation.labels),
    }


def _three_harmony_snapshot(result) -> dict:
    return {
        "element": result.element,
        "branches": result.branches,
        "members": [_branch_ref_snapshot(ref) for ref in result.members],
        "present_branches": result.present_branches,
        "missing_branches": result.missing_branches,
        "scope": result.scope,
        "formed": result.formed,
        "formation_rule": result.formation_rule,
    }


def _branch_relations_snapshot(relations) -> dict:
    return {
        "primary_pairs": [_branch_pair_snapshot(pair) for pair in relations.primary_pairs],
        "primary_changed_pairs": [
            _branch_pair_snapshot(pair) for pair in relations.primary_changed_pairs
        ],
        "changed_pairs": [_branch_pair_snapshot(pair) for pair in relations.changed_pairs],
        "three_harmonies": [
            _three_harmony_snapshot(result) for result in relations.three_harmonies
        ],
        "six_combine_hexagram": relations.six_combine_hexagram,
        "six_clash_hexagram": relations.six_clash_hexagram,
        "changed_pairs_evaluated": relations.changed_pairs_evaluated,
        "count_hidden_moving": relations.count_hidden_moving,
    }


def _hidden_spirit_snapshot(spirit) -> dict:
    return {
        "hidden_row": _row_snapshot(spirit.hidden_row),
        "hidden_status": _status_snapshot(spirit.hidden_status),
        "flying_row": _row_snapshot(spirit.flying_line.row),
        "flying_status": _status_snapshot(spirit.flying_line.status),
        "relation": spirit.relation,
        "relation_label": spirit.relation_label,
    }


def _check_reading(recorder: _Recorder, case: str, reading, values: tuple[int, ...]) -> bool:
    passed = True
    primary_bits = _bits(values)
    changed_values = _changed(values)
    changed_bits = _bits(changed_values)
    primary_metadata = METADATA_BY_BITS[primary_bits]
    changed_metadata = METADATA_BY_BITS[changed_bits]
    for name, actual, expected in (
        ("primary_metadata", asdict(reading.primary_metadata), primary_metadata),
        ("changed_metadata", asdict(reading.changed_metadata), changed_metadata),
        ("changed_values", reading.changed.values, changed_values),
    ):
        passed = recorder.equal(case, name, actual, expected) and passed

    reference_element = primary_metadata["palace_element"]
    expected_primary = _rows(primary_bits, values, reference_element)
    expected_changed = _rows(changed_bits, changed_values, reference_element)
    for index, analyzed in enumerate(reading.primary_rows):
        passed = recorder.equal(
            case, f"primary_rows[{index}]", _row_snapshot(analyzed.row), expected_primary[index]
        ) and passed
        passed = recorder.equal(
            case,
            f"primary_status[{index}]",
            _status_snapshot(analyzed.status),
            _status(expected_primary[index]["branch"], moving=expected_primary[index]["dong"]),
        ) and passed
    for index, row in enumerate(reading.changed_rows):
        passed = recorder.equal(
            case, f"changed_rows[{index}]", _row_snapshot(row), expected_changed[index]
        ) and passed

    expected_relations = [
        _moving_relation(primary, changed)
        for primary, changed in zip(expected_primary, expected_changed)
        if primary["dong"]
    ]
    actual_relations = [_relation_snapshot(relation) for relation in reading.moving_relations]
    passed = recorder.equal(
        case, "moving_relations", actual_relations, expected_relations
    ) and passed

    expected_branch_relations = _branch_relations(expected_primary, expected_changed)
    passed = recorder.equal(
        case,
        "branch_relations",
        _branch_relations_snapshot(reading.branch_relations),
        expected_branch_relations,
    ) and passed

    expected_missing, expected_hidden = _hidden_spirits(
        expected_primary, primary_metadata
    )
    passed = recorder.equal(
        case, "missing_relations", list(reading.missing_relations), expected_missing
    ) and passed
    passed = recorder.equal(
        case,
        "hidden_spirits",
        [_hidden_spirit_snapshot(spirit) for spirit in reading.hidden_spirits],
        expected_hidden,
    ) and passed
    passed = recorder.equal(
        case,
        "structural_analysis",
        _structural_analysis_snapshot(reading.structural_analysis),
        _expected_structural_analysis(values),
    ) and passed
    return passed


def _check_probability(recorder: _Recorder) -> bool:
    statistics = casting_statistics()
    line_counts = {
        total: sum(
            1
            for coins in itertools.product((False, True), repeat=3)
            if 6 + sum(coins) == total
        )
        for total in (6, 7, 8, 9)
    }
    expected_line_values = {
        value: Fraction(count, 8) for value, count in line_counts.items()
    }
    actual_line_values = {
        int(item.value): Fraction(
            item.probability.numerator, item.probability.denominator
        )
        for item in statistics.line_values
    }
    expected_distribution = {
        count: Fraction(comb(6, count) * 3 ** (6 - count), 4**6)
        for count in range(7)
    }
    actual_distribution = {
        item.count: Fraction(
            item.probability.numerator, item.probability.denominator
        )
        for item in statistics.moving_line_counts
    }
    checks = (
        ("line_values", actual_line_values, expected_line_values),
        ("moving_line", Fraction(
            statistics.moving_line.numerator, statistics.moving_line.denominator
        ), Fraction(1, 4)),
        ("moving_counts", actual_distribution, expected_distribution),
        ("no_moving", Fraction(
            statistics.no_moving_lines.numerator,
            statistics.no_moving_lines.denominator,
        ), Fraction(3, 4) ** 6),
        ("at_least_one", Fraction(
            statistics.at_least_one_moving_line.numerator,
            statistics.at_least_one_moving_line.denominator,
        ), 1 - Fraction(3, 4) ** 6),
        ("primary_hexagram", Fraction(
            statistics.primary_hexagram.numerator,
            statistics.primary_hexagram.denominator,
        ), Fraction(1, 64)),
    )
    return all(
        recorder.equal("probability", field, actual, expected)
        for field, actual, expected in checks
    )


def run_self_check() -> SelfCheckResult:
    recorder = _Recorder()
    provider = SwissEphemerisCalendarProvider()
    calendar = provider.for_timestamp(REFERENCE_TIME, day_boundary="zi")
    expected_calendar = {
        "year": "Bính Ngọ",
        "month": "Bính Thân",
        "day": "Mậu Thìn",
        "hour": "Mậu Ngọ",
        "term": "Lập Thu",
    }
    calendar_ok = all(
        recorder.equal("calendar", field, actual, expected)
        for field, actual, expected in (
            ("year", str(calendar.year), expected_calendar["year"]),
            ("month", str(calendar.month), expected_calendar["month"]),
            ("day", str(calendar.day), expected_calendar["day"]),
            ("hour", str(calendar.hour), expected_calendar["hour"]),
            ("term", calendar.current_term, expected_calendar["term"]),
        )
    )
    probability_ok = _check_probability(recorder)

    builder = ReadingBuilder()
    metadata_passed = 0
    stable_passed = 0
    for bits, expected in sorted(METADATA_BY_BITS.items()):
        values = tuple(7 if bits & (1 << index) else 8 for index in range(6))
        reading = builder.build(Hexagram.from_values(values), calendar)
        if recorder.equal(
            f"hexagram bits={bits:06b}",
            "metadata",
            asdict(reading.primary_metadata),
            expected,
        ):
            metadata_passed += 1
        if _check_reading(recorder, f"stable bits={bits:06b}", reading, values):
            stable_passed += 1

    combinations_passed = 0
    for values in itertools.product((6, 7, 8, 9), repeat=6):
        reading = builder.build(Hexagram.from_values(values), calendar)
        if _check_reading(recorder, f"cast={values}", reading, values):
            combinations_passed += 1

    return SelfCheckResult(
        calendar_passed=int(calendar_ok),
        probability_passed=int(probability_ok),
        metadata_passed=metadata_passed,
        stable_readings_passed=stable_passed,
        cast_combinations_passed=combinations_passed,
        failure_count=recorder.count,
        failures=tuple(recorder.messages),
    )


def main() -> int:
    result = run_self_check()
    print(f"Calendar: {result.calendar_passed}/1")
    print(f"Probability: {result.probability_passed}/1")
    print(f"Metadata: {result.metadata_passed}/64")
    print(f"Stable readings: {result.stable_readings_passed}/64")
    print(f"Cast combinations: {result.cast_combinations_passed}/4096")
    if result.failures:
        print(f"Failures: {result.failure_count}")
        for failure in result.failures:
            print(f"  - {failure}")
        if result.failure_count > len(result.failures):
            print(f"  ... {result.failure_count - len(result.failures)} additional failures")
    return 0 if result.success else 1


if __name__ == "__main__":
    raise SystemExit(main())
