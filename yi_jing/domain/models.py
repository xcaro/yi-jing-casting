from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Iterable

from yi_jing.domain.data import (
    BRANCH_ELEMENT,
    BRANCHES,
    SIX_RELATIONS_ORDER,
    stem_branch_indices,
)


def _validate_position(position: int) -> None:
    if type(position) is not int or not 1 <= position <= 6:
        raise ValueError("Vị trí hào phải là số nguyên trong khoảng 1..6")


class LineValue(IntEnum):
    OLD_YIN = 6
    YOUNG_YANG = 7
    YOUNG_YIN = 8
    OLD_YANG = 9

    @property
    def is_yang(self) -> bool:
        return self in (LineValue.YOUNG_YANG, LineValue.OLD_YANG)

    @property
    def is_moving(self) -> bool:
        return self in (LineValue.OLD_YIN, LineValue.OLD_YANG)

    @property
    def changed(self) -> LineValue:
        if self is LineValue.OLD_YIN:
            return LineValue.YOUNG_YANG
        if self is LineValue.OLD_YANG:
            return LineValue.YOUNG_YIN
        return self


@dataclass(frozen=True, slots=True)
class CastLineResult:
    value: LineValue | int
    coins: tuple[bool, bool, bool]

    def __post_init__(self) -> None:
        object.__setattr__(self, "value", LineValue(self.value))
        coins = tuple(self.coins)
        if len(coins) != 3 or any(type(coin) is not bool for coin in coins):
            raise ValueError("Một kết quả gieo hào phải có đúng ba mặt đồng xu")
        if int(self.value) != 6 + sum(coins):
            raise ValueError("Tổng ba đồng xu không khớp giá trị hào")
        object.__setattr__(self, "coins", coins)


@dataclass(frozen=True, slots=True)
class RationalProbability:
    numerator: int
    denominator: int

    def __post_init__(self) -> None:
        from fractions import Fraction

        if self.denominator <= 0 or self.numerator < 0:
            raise ValueError("Xác suất phải là một phân số không âm")
        reduced = Fraction(self.numerator, self.denominator)
        if reduced > 1:
            raise ValueError("Xác suất không được lớn hơn 1")
        object.__setattr__(self, "numerator", reduced.numerator)
        object.__setattr__(self, "denominator", reduced.denominator)

    @property
    def decimal(self) -> float:
        return self.numerator / self.denominator


@dataclass(frozen=True, slots=True)
class LineValueProbability:
    value: LineValue | int
    probability: RationalProbability

    def __post_init__(self) -> None:
        object.__setattr__(self, "value", LineValue(self.value))


@dataclass(frozen=True, slots=True)
class MovingLineCountProbability:
    count: int
    probability: RationalProbability

    def __post_init__(self) -> None:
        if not 0 <= self.count <= 6:
            raise ValueError("Số hào động phải nằm trong khoảng 0..6")


@dataclass(frozen=True, slots=True)
class CastingStatistics:
    line_values: tuple[LineValueProbability, ...]
    moving_line: RationalProbability
    moving_line_counts: tuple[MovingLineCountProbability, ...]
    no_moving_lines: RationalProbability
    at_least_one_moving_line: RationalProbability
    primary_hexagram: RationalProbability

    def __post_init__(self) -> None:
        if tuple(item.value for item in self.line_values) != tuple(LineValue):
            raise ValueError("Thống kê phải chứa đủ xác suất 6/7/8/9")
        if tuple(item.count for item in self.moving_line_counts) != tuple(range(7)):
            raise ValueError("Thống kê phải chứa đủ số hào động 0..6")


@dataclass(frozen=True, slots=True)
class Line:
    position: int
    value: LineValue | int

    def __post_init__(self) -> None:
        _validate_position(self.position)
        try:
            value = LineValue(self.value)
        except (TypeError, ValueError) as exc:
            raise ValueError("Giá trị hào phải là 6, 7, 8 hoặc 9") from exc
        object.__setattr__(self, "value", value)

    @property
    def is_yang(self) -> bool:
        return self.value.is_yang

    @property
    def is_moving(self) -> bool:
        return self.value.is_moving

    def transformed(self) -> Line:
        return Line(self.position, self.value.changed)


@dataclass(frozen=True, slots=True)
class Hexagram:
    lines: tuple[Line, ...]

    def __post_init__(self) -> None:
        lines = tuple(self.lines)
        if len(lines) != 6:
            raise ValueError("Một quẻ phải có đúng sáu hào")
        if tuple(line.position for line in lines) != (1, 2, 3, 4, 5, 6):
            raise ValueError("Các hào phải theo thứ tự Sơ → Thượng")
        object.__setattr__(self, "lines", lines)

    @classmethod
    def from_values(cls, values: Iterable[int | LineValue]) -> Hexagram:
        return cls(tuple(Line(position, value) for position, value in enumerate(values, 1)))

    @property
    def values(self) -> tuple[int, ...]:
        return tuple(int(line.value) for line in self.lines)

    @property
    def bits(self) -> int:
        return sum(1 << (line.position - 1) for line in self.lines if line.is_yang)

    @property
    def moving_positions(self) -> tuple[int, ...]:
        return tuple(line.position for line in self.lines if line.is_moving)

    def transformed(self) -> Hexagram:
        return Hexagram(tuple(line.transformed() for line in self.lines))


@dataclass(frozen=True, slots=True)
class StemBranch:
    stem: str
    branch: str

    def __post_init__(self) -> None:
        stem_branch_indices(self.stem, self.branch)

    def __str__(self) -> str:
        return f"{self.stem} {self.branch}"


@dataclass(frozen=True, slots=True)
class CalendarContext:
    year: StemBranch
    month: StemBranch
    day: StemBranch
    hour: StemBranch
    input_text: str = ""
    current_term: str = ""
    day_boundary: str = "zi"

    def __post_init__(self) -> None:
        if self.day_boundary not in ("zi", "midnight"):
            raise ValueError("day_boundary phải là 'zi' hoặc 'midnight'")


@dataclass(frozen=True, slots=True)
class HexagramMetadata:
    bits: int
    name_vi: str
    name_han: str
    king_wen: int
    upper: str
    lower: str
    palace: str
    palace_element: str
    rank: int
    rank_name: str
    shi: int
    ying: int

    def __post_init__(self) -> None:
        if not 0 <= self.bits < 64:
            raise ValueError("Bit pattern của quẻ phải nằm trong khoảng 0..63")
        if not 1 <= self.king_wen <= 64:
            raise ValueError("Số King Wen phải nằm trong khoảng 1..64")
        if not 1 <= self.rank <= 8:
            raise ValueError("Cấp cung phải nằm trong khoảng 1..8")
        if not (1 <= self.shi <= 6 and 1 <= self.ying <= 6):
            raise ValueError("Vị trí Thế/Ứng phải nằm trong khoảng 1..6")


@dataclass(frozen=True, slots=True)
class TrigramElementRelation:
    source_trigram: str
    target_trigram: str
    source_element: str
    target_element: str
    relation: str
    label: str

    def __post_init__(self) -> None:
        valid_relations = {
            "same",
            "source_generates_target",
            "target_generates_source",
            "source_controls_target",
            "target_controls_source",
        }
        if self.relation not in valid_relations:
            raise ValueError("Quan hệ ngũ hành giữa hai quái không hợp lệ")


@dataclass(frozen=True, slots=True)
class StructuralHexagram:
    kind: str
    hexagram: Hexagram
    metadata: HexagramMetadata
    lower_to_upper: TrigramElementRelation
    upper_to_lower: TrigramElementRelation
    changed_position: int | None = None

    def __post_init__(self) -> None:
        valid_kinds = {"primary", "mutual", "reversed", "opposite", "single-line"}
        if self.kind not in valid_kinds:
            raise ValueError("Loại quẻ cấu trúc không hợp lệ")
        if self.metadata.bits != self.hexagram.bits:
            raise ValueError("Metadata không khớp quẻ cấu trúc")
        if any(line.is_moving for line in self.hexagram.lines):
            raise ValueError("Quẻ cấu trúc phải được chuẩn hóa thành hào 7/8")
        if self.kind == "single-line":
            if self.changed_position not in range(1, 7):
                raise ValueError("Quẻ đổi riêng hào phải ghi vị trí 1..6")
        elif self.changed_position is not None:
            raise ValueError("Chỉ quẻ đổi riêng hào mới có changed_position")


@dataclass(frozen=True, slots=True)
class StructuralAnalysis:
    primary: StructuralHexagram
    mutual: StructuralHexagram
    reversed: StructuralHexagram
    opposite: StructuralHexagram
    single_line_changes: tuple[StructuralHexagram, ...]

    def __post_init__(self) -> None:
        if self.primary.kind != "primary":
            raise ValueError("StructuralAnalysis.primary phải là quẻ chủ")
        if self.mutual.kind != "mutual":
            raise ValueError("StructuralAnalysis.mutual phải là quẻ hỗ")
        if self.reversed.kind != "reversed":
            raise ValueError("StructuralAnalysis.reversed phải là quẻ tổng")
        if self.opposite.kind != "opposite":
            raise ValueError("StructuralAnalysis.opposite phải là quẻ thác")
        positions = tuple(item.changed_position for item in self.single_line_changes)
        if (
            any(item.kind != "single-line" for item in self.single_line_changes)
            or len(positions) != len(set(positions))
            or any(position not in range(1, 7) for position in positions)
        ):
            raise ValueError("Danh sách quẻ đổi riêng hào không hợp lệ")

@dataclass(frozen=True, slots=True)
class SixLineRow:
    position: int
    value: LineValue | int
    branch: str
    stem: str
    element: str
    six_relation: str
    role: str
    god: str

    def __post_init__(self) -> None:
        _validate_position(self.position)
        stem_branch_indices(self.stem, self.branch)
        if BRANCH_ELEMENT[self.branch] != self.element:
            raise ValueError("Địa chi và ngũ hành của hào không khớp")
        object.__setattr__(self, "value", LineValue(self.value))

    @property
    def is_moving(self) -> bool:
        return self.value.is_moving

@dataclass(frozen=True, slots=True)
class LineTimeStatus:
    seasonal_state: str
    month_relation: str
    day_relation: str
    month_combine: bool = False
    day_combine: bool = False
    empty: bool = False
    month_break: bool = False
    day_clash: bool = False
    hidden_moving: bool = False
    day_break: bool = False
    clash_empty: bool = False
    combine_empty: bool = False
    labels: tuple[str, ...] = field(default_factory=tuple)

@dataclass(frozen=True, slots=True)
class AnalyzedLine:
    row: SixLineRow
    status: LineTimeStatus


@dataclass(frozen=True, slots=True)
class MovingLineRelation:
    position: int
    value: LineValue | int
    from_branch: str
    to_branch: str
    from_element: str
    to_element: str
    hoi_dau_sinh: bool = False
    hoi_dau_khac: bool = False
    hoa_dong_hanh: bool = False
    sinh_xuat: bool = False
    khac_xuat: bool = False
    hoa_tien: bool = False
    hoa_thoai: bool = False
    hoa_hop: bool = False
    hoa_xung: bool = False
    hoa_khong: bool = False
    hoa_pha: bool = False
    hoa_mo: bool = False
    hoa_tuyet: bool = False
    phuc_ngam: bool = False
    phan_ngam: bool = False
    labels: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        _validate_position(self.position)
        object.__setattr__(self, "value", LineValue(self.value))
        if not self.value.is_moving:
            raise ValueError("Quan hệ biến hóa chỉ áp dụng cho hào động")
        if len(self.labels) != len(set(self.labels)):
            raise ValueError("Nhãn quan hệ hào động không được trùng")


@dataclass(frozen=True, slots=True)
class BranchLineRef:
    """A branch occurrence participating in a whole-reading relation."""

    source: str
    position: int
    branch: str
    moving: bool = False
    hidden_moving: bool = False

    def __post_init__(self) -> None:
        if self.source not in ("primary", "changed"):
            raise ValueError("Nguồn hào phải là 'primary' hoặc 'changed'")
        _validate_position(self.position)
        if self.branch not in BRANCHES:
            raise ValueError(f"Địa chi không hợp lệ: {self.branch}")

    @property
    def active(self) -> bool:
        return self.moving or self.hidden_moving


@dataclass(frozen=True, slots=True)
class BranchPairRelation:
    first: BranchLineRef
    second: BranchLineRef
    six_combine: bool = False
    six_clash: bool = False
    three_punishment: bool = False
    self_punishment: bool = False
    harm: bool = False
    branch_break: bool = False
    labels: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if self.first == self.second:
            raise ValueError("Quan hệ địa chi cần hai lần xuất hiện khác nhau")
        if not self.labels:
            raise ValueError("Quan hệ địa chi phải có ít nhất một nhãn")
        if len(self.labels) != len(set(self.labels)):
            raise ValueError("Nhãn quan hệ địa chi không được trùng")

    @property
    def involves_moving_line(self) -> bool:
        return self.first.moving or self.second.moving


@dataclass(frozen=True, slots=True)
class ThreeHarmonyResult:
    element: str
    branches: tuple[str, str, str]
    members: tuple[BranchLineRef, ...]
    present_branches: tuple[str, ...]
    missing_branches: tuple[str, ...]
    scope: str
    formed: bool
    formation_rule: str

    def __post_init__(self) -> None:
        if self.scope not in (
            "primary",
            "inner-transformation",
            "outer-transformation",
        ):
            raise ValueError("Phạm vi Tam hợp không hợp lệ")
        if len(set(self.present_branches)) < 2:
            raise ValueError("Ứng viên Tam hợp phải có ít nhất hai chi khác nhau")
        if set(self.present_branches) | set(self.missing_branches) != set(self.branches):
            raise ValueError("Các chi hiện diện/thiếu không khớp bộ Tam hợp")
        if self.formed and self.missing_branches:
            raise ValueError("Tam hợp thiếu chi không thể thành cục")

    @property
    def complete(self) -> bool:
        return not self.missing_branches


@dataclass(frozen=True, slots=True)
class HexagramBranchRelations:
    primary_pairs: tuple[BranchPairRelation, ...]
    primary_changed_pairs: tuple[BranchPairRelation, ...]
    changed_pairs: tuple[BranchPairRelation, ...]
    three_harmonies: tuple[ThreeHarmonyResult, ...]
    six_combine_hexagram: bool = False
    six_clash_hexagram: bool = False
    changed_pairs_evaluated: bool = False
    count_hidden_moving: bool = True

    @property
    def moving_pairs(self) -> tuple[BranchPairRelation, ...]:
        return tuple(
            relation
            for relation in (
                *self.primary_pairs,
                *self.primary_changed_pairs,
                *self.changed_pairs,
            )
            if relation.involves_moving_line
        )


@dataclass(frozen=True, slots=True)
class HiddenSpirit:
    """A missing Six Relation borrowed from the pure hexagram of its palace."""

    hidden_row: SixLineRow
    hidden_status: LineTimeStatus
    flying_line: AnalyzedLine
    relation: str
    relation_label: str

    def __post_init__(self) -> None:
        if self.hidden_row.position != self.flying_line.row.position:
            raise ValueError("Phi thần và Phục thần phải ở cùng vị trí")
        valid = {
            "flying_generates_hidden",
            "hidden_generates_flying",
            "flying_controls_hidden",
            "hidden_controls_flying",
        }
        if self.relation not in valid:
            raise ValueError("Quan hệ Phi–Phục không hợp lệ")

    @property
    def position(self) -> int:
        return self.hidden_row.position


@dataclass(frozen=True, slots=True)
class Reading:
    primary: Hexagram
    changed: Hexagram
    primary_metadata: HexagramMetadata
    changed_metadata: HexagramMetadata
    calendar: CalendarContext
    primary_rows: tuple[AnalyzedLine, ...]
    changed_rows: tuple[SixLineRow, ...]
    moving_relations: tuple[MovingLineRelation, ...]
    branch_relations: HexagramBranchRelations
    missing_relations: tuple[str, ...]
    hidden_spirits: tuple[HiddenSpirit, ...]
    structural_analysis: StructuralAnalysis
    day_clash_policy: str = "strength"

    def __post_init__(self) -> None:
        if len(self.primary_rows) != 6 or len(self.changed_rows) != 6:
            raise ValueError("Một Reading phải có đúng sáu dòng cho mỗi quẻ")
        if self.changed != self.primary.transformed():
            raise ValueError("Quẻ biến không khớp với quẻ chủ")
        if (
            self.primary_metadata.bits != self.primary.bits
            or self.changed_metadata.bits != self.changed.bits
        ):
            raise ValueError("Thông tin quẻ không khớp với các hào")
        for line, primary, changed in zip(self.primary.lines, self.primary_rows, self.changed_rows):
            if (
                primary.row.position != line.position
                or changed.position != line.position
                or primary.row.value != line.value
                or changed.value != line.value.changed
            ):
                raise ValueError("Vị trí hoặc giá trị dòng Lục Hào không khớp với quẻ")
        if tuple(r.position for r in self.moving_relations) != self.primary.moving_positions:
            raise ValueError("Quan hệ biến phải khớp từng vị trí hào động")
        present = {item.row.six_relation for item in self.primary_rows}
        expected_missing = tuple(name for name in SIX_RELATIONS_ORDER if name not in present)
        hidden_relations = tuple(
            spirit.hidden_row.six_relation for spirit in self.hidden_spirits
        )
        if hidden_relations != self.missing_relations or self.missing_relations != expected_missing:
            raise ValueError("Phục thần phải khớp các Lục thân vắng mặt")
        if any(
            spirit.flying_line != self.primary_rows[spirit.position - 1]
            for spirit in self.hidden_spirits
        ):
            raise ValueError("Phi thần phải là hào quẻ chủ cùng vị trí với Phục thần")
        if self.structural_analysis.primary.hexagram.bits != self.primary.bits:
            raise ValueError("Phân tích cấu trúc không khớp quẻ chủ")
        structural_positions = tuple(
            item.changed_position
            for item in self.structural_analysis.single_line_changes
        )
        if structural_positions != self.primary.moving_positions:
            raise ValueError("Quẻ đổi riêng hào phải khớp các hào động")


@dataclass(frozen=True, slots=True)
class ReadingReport:
    reading: Reading
    casting: tuple[CastLineResult, ...]
    statistics: CastingStatistics

    def __post_init__(self) -> None:
        casting = tuple(self.casting)
        if len(casting) not in (0, 6):
            raise ValueError("Dữ liệu audit phải có không hoặc đúng sáu lần gieo")
        if (
            casting
            and tuple(int(item.value) for item in casting)
            != self.reading.primary.values
        ):
            raise ValueError("Dữ liệu audit không khớp quẻ chủ")
        object.__setattr__(self, "casting", casting)
