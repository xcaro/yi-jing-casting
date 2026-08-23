from __future__ import annotations

import json
from dataclasses import fields, is_dataclass
from enum import Enum
from typing import Mapping

from yi_jing.domain.config import coerce_report_sections
from yi_jing.domain.models import (
    Hexagram,
    RationalProbability,
    Reading,
    ReadingReport,
)
from yi_jing.domain.probability import casting_statistics
from yi_jing.domain.rules import void_branches


SCHEMA_VERSION = 1


def _primitive(value):
    if isinstance(value, RationalProbability):
        return {
            "numerator": value.numerator,
            "denominator": value.denominator,
            "decimal": value.decimal,
        }
    if isinstance(value, Hexagram):
        return {
            "values": list(value.values),
            "bits": value.bits,
            "moving_positions": list(value.moving_positions),
        }
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value):
        return {field.name: _primitive(getattr(value, field.name)) for field in fields(value)}
    if isinstance(value, Mapping):
        return {str(key): _primitive(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_primitive(item) for item in value]
    if isinstance(value, (set, frozenset)):
        return [_primitive(item) for item in sorted(value)]
    return value


def _hexagram_with_metadata(hexagram, metadata):
    return {**_primitive(hexagram), "metadata": _primitive(metadata)}


def _structural_hexagram(item):
    return {
        "kind": item.kind,
        "changed_position": item.changed_position,
        **_hexagram_with_metadata(item.hexagram, item.metadata),
        "lower_to_upper": _primitive(item.lower_to_upper),
        "upper_to_lower": _primitive(item.upper_to_lower),
    }


class JsonReportRenderer:
    """Serialize a reading as the stable, versioned JSON report schema."""

    def render(self, report: Reading | ReadingReport, sections=None) -> str:
        if isinstance(report, Reading):
            report = ReadingReport(report, (), casting_statistics())
        enabled = coerce_report_sections(sections)
        reading = report.reading
        facts = {}
        inferences = {}

        if enabled.header:
            facts["title"] = "Kinh Dịch — Tam Tiền Lục Hào"
        if enabled.casting:
            facts["casting"] = [
                {
                    "position": position,
                    "coins": list(result.coins),
                    "value": int(result.value),
                    "moving": result.value.is_moving,
                }
                for position, result in enumerate(report.casting, 1)
            ]
        if enabled.ganzhi:
            facts["calendar"] = _primitive(reading.calendar)
        if enabled.primary_hexagram:
            facts["primary_hexagram"] = _hexagram_with_metadata(
                reading.primary, reading.primary_metadata
            )
        if enabled.changed_hexagram:
            facts["changed_hexagram"] = _hexagram_with_metadata(
                reading.changed, reading.changed_metadata
            )
        if enabled.derived_hexagrams:
            analysis = reading.structural_analysis
            facts["derived_hexagrams"] = {
                "primary": _structural_hexagram(analysis.primary),
                "mutual": _structural_hexagram(analysis.mutual),
                "reversed": _structural_hexagram(analysis.reversed),
                "opposite": _structural_hexagram(analysis.opposite),
                "single_line_changes": [
                    _structural_hexagram(item)
                    for item in analysis.single_line_changes
                ],
            }
        if enabled.moving_lines:
            facts["moving_positions"] = list(reading.primary.moving_positions)
        if enabled.primary_lines:
            facts["primary_lines"] = [
                _primitive(analyzed.row) for analyzed in reading.primary_rows
            ]
        if enabled.changed_lines:
            facts["changed_lines"] = [
                _primitive(row) for row in reading.changed_rows
            ]
            facts["changed_line_relation_reference"] = {
                "palace": reading.primary_metadata.palace,
                "element": reading.primary_metadata.palace_element,
            }
        if enabled.line_comparison:
            facts["line_comparison"] = [
                {
                    "position": primary.row.position,
                    "moving": primary.row.is_moving,
                    "primary": _primitive(primary.row),
                    "changed": _primitive(changed),
                }
                for primary, changed in zip(
                    reading.primary_rows, reading.changed_rows
                )
            ]
        if enabled.time_influences:
            facts["time_influences"] = {
                "day": _primitive(reading.calendar.day),
                "month": _primitive(reading.calendar.month),
                "void_branches": list(
                    void_branches(
                        reading.calendar.day.stem, reading.calendar.day.branch
                    )
                ),
            }
            inferences["day_clash_policy"] = reading.day_clash_policy
        if enabled.casting_statistics:
            facts["casting_statistics"] = _primitive(report.statistics)
            facts["casting_statistics"]["audit_note"] = (
                "Ba mặt đồng xu chỉ phục vụ audit; thứ tự không thêm thông tin "
                "Lục Hào sau khi đã có tổng 6/7/8/9."
            )
        if enabled.legend:
            facts["legend"] = {
                "old_yang": "9 — Lão dương, biến âm",
                "old_yin": "6 — Lão âm, biến dương",
            }

        if enabled.primary_line_time_statuses:
            inferences["primary_line_time_statuses"] = [
                {
                    "position": analyzed.row.position,
                    "status": _primitive(analyzed.status),
                }
                for analyzed in reading.primary_rows
            ]
        if enabled.moving_line_relations:
            inferences["moving_line_relations"] = _primitive(
                reading.moving_relations
            )
        if enabled.branch_relations:
            inferences["branch_relations"] = _primitive(reading.branch_relations)
        if enabled.hidden_spirits:
            inferences["hidden_spirits"] = {
                "missing_relations": list(reading.missing_relations),
                "spirits": _primitive(reading.hidden_spirits),
            }

        document = {
            "schema_version": SCHEMA_VERSION,
            "facts": facts,
            "rule_inferences": inferences,
        }
        return json.dumps(document, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
