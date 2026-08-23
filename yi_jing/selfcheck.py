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

from yi_jing.application.reading import ReadingBuilder
from yi_jing.domain.models import Hexagram
from yi_jing.infrastructure.calendar import SwissEphemerisCalendarProvider
from yi_jing.selfcheck_reference import (
    ABSOLUTE,
    ADVANCE,
    BRANCH_ELEMENT,
    CLASH,
    COMBINE,
    CONTROLS,
    DAY_BRANCH,
    EMPTY_BRANCHES,
    GENERATES,
    METADATA_BY_BITS,
    MONTH_BRANCH,
    NAJIA_BRANCHES,
    NAJIA_STEMS,
    RETREAT,
    SIX_GODS,
    TOMB,
)


REFERENCE_TIME = datetime(
    2026, 8, 22, 12, 0, 0, tzinfo=timezone(timedelta(hours=7))
)
MAX_REPORTED_FAILURES = 50


@dataclass(frozen=True, slots=True)
class SelfCheckResult:
    calendar_passed: int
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


def _status(branch: str, *, moving: bool) -> dict:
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
    hidden_moving = day_clash and not moving and (
        state in ("Vượng", "Tướng") or day_relation in ("sinh", "dong_hanh")
    )
    day_break = day_clash and not moving and not hidden_moving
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


def _bits(values: tuple[int, ...]) -> int:
    return sum(1 << index for index, value in enumerate(values) if value in (7, 9))


def _changed(values: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(7 if value == 6 else 8 if value == 9 else value for value in values)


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
    passed = recorder.equal(case, "moving_relations", actual_relations, expected_relations) and passed
    return passed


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
        metadata_passed=metadata_passed,
        stable_readings_passed=stable_passed,
        cast_combinations_passed=combinations_passed,
        failure_count=recorder.count,
        failures=tuple(recorder.messages),
    )


def main() -> int:
    result = run_self_check()
    print(f"Calendar: {result.calendar_passed}/1")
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
