from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Mapping


REPORT_SECTION_KEYS = (
    "casting",
    "casting_statistics",
    "header",
    "ganzhi",
    "primary_hexagram",
    "changed_hexagram",
    "derived_hexagrams",
    "moving_lines",
    "primary_lines",
    "primary_line_time_statuses",
    "changed_lines",
    "line_comparison",
    "moving_line_relations",
    "branch_relations",
    "hidden_spirits",
    "time_influences",
    "legend",
)


@dataclass(frozen=True, slots=True)
class ReportSections:
    casting: bool = True
    casting_statistics: bool = False
    header: bool = True
    ganzhi: bool = True
    primary_hexagram: bool = True
    changed_hexagram: bool = True
    derived_hexagrams: bool = False
    moving_lines: bool = True
    primary_lines: bool = True
    primary_line_time_statuses: bool = True
    changed_lines: bool = True
    line_comparison: bool = True
    moving_line_relations: bool = True
    branch_relations: bool = True
    hidden_spirits: bool = True
    time_influences: bool = True
    legend: bool = True

    def __post_init__(self) -> None:
        invalid = [
            key for key, value in self.to_dict().items() if not isinstance(value, bool)
        ]
        if invalid:
            names = ", ".join(sorted(invalid))
            raise ValueError(f"Giá trị section phải là true/false: {names}")

    @classmethod
    def from_mapping(cls, sections: Mapping[str, bool] | None = None) -> ReportSections:
        if sections is None:
            return cls()
        if not isinstance(sections, Mapping):
            raise ValueError("report_sections phải là một JSON object")
        unknown = set(sections) - set(REPORT_SECTION_KEYS)
        if unknown:
            names = ", ".join(sorted(unknown))
            raise ValueError(f"Section báo cáo không hợp lệ: {names}")
        return cls(**dict(sections))

    def to_dict(self) -> dict[str, bool]:
        return asdict(self)


def coerce_report_sections(
    sections: ReportSections | Mapping[str, bool] | None,
) -> ReportSections:
    if isinstance(sections, ReportSections):
        return sections
    return ReportSections.from_mapping(sections)
