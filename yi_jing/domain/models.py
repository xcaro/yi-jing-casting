from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Iterable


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
class Line:
    position: int
    value: LineValue | int

    def __post_init__(self) -> None:
        if not 1 <= self.position <= 6:
            raise ValueError("Vị trí hào phải nằm trong khoảng 1..6")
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
        from yi_jing.domain.data import BRANCHES, STEMS

        if self.stem not in STEMS:
            raise ValueError(f"Thiên can không hợp lệ: {self.stem}")
        if self.branch not in BRANCHES:
            raise ValueError(f"Địa chi không hợp lệ: {self.branch}")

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
        if not 1 <= self.position <= 6:
            raise ValueError("Vị trí hào phải nằm trong khoảng 1..6")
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
        object.__setattr__(self, "value", LineValue(self.value))
        if not self.value.is_moving:
            raise ValueError("Quan hệ biến hóa chỉ áp dụng cho hào động")
        if len(self.labels) != len(set(self.labels)):
            raise ValueError("Nhãn quan hệ hào động không được trùng")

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
    day_clash_policy: str = "strength"

    def __post_init__(self) -> None:
        if len(self.primary_rows) != 6 or len(self.changed_rows) != 6:
            raise ValueError("Một Reading phải có đúng sáu dòng cho mỗi quẻ")
        if self.changed != self.primary.transformed():
            raise ValueError("Quẻ biến không khớp với quẻ chủ")
        if len(self.moving_relations) != len(self.primary.moving_positions):
            raise ValueError("Số quan hệ biến phải bằng số hào động")
