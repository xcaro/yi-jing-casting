from __future__ import annotations

import json
from pathlib import Path


REPORT_SECTION_KEYS = (
    "casting",
    "header",
    "ganzhi",
    "primary_hexagram",
    "changed_hexagram",
    "moving_lines",
    "primary_lines",
    "primary_line_time_statuses",
    "changed_lines",
    "line_comparison",
    "moving_line_relations",
    "time_influences",
    "legend",
)
DEFAULT_REPORT_SECTIONS = {key: True for key in REPORT_SECTION_KEYS}
DEFAULT_REPORT_CONFIG_PATH = Path(__file__).with_name("report_config.json")


def normalize_report_sections(sections=None):
    """Validate a partial section map and merge it with enabled defaults."""
    if sections is None:
        return DEFAULT_REPORT_SECTIONS.copy()
    if not isinstance(sections, dict):
        raise ValueError("report_sections phải là một JSON object")

    unknown = set(sections) - set(REPORT_SECTION_KEYS)
    if unknown:
        names = ", ".join(sorted(unknown))
        raise ValueError(f"Section báo cáo không hợp lệ: {names}")

    invalid = [key for key, value in sections.items() if not isinstance(value, bool)]
    if invalid:
        names = ", ".join(sorted(invalid))
        raise ValueError(f"Giá trị section phải là true/false: {names}")

    result = DEFAULT_REPORT_SECTIONS.copy()
    result.update(sections)
    return result


def load_report_sections(path=DEFAULT_REPORT_CONFIG_PATH):
    config_path = Path(path)
    try:
        with config_path.open(encoding="utf-8") as file:
            config = json.load(file)
    except OSError as exc:
        raise ValueError(f"Không đọc được file config: {config_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON không hợp lệ trong file config: {config_path}") from exc

    if not isinstance(config, dict) or "report_sections" not in config:
        raise ValueError("Config phải chứa JSON object 'report_sections'")
    unknown_top_level = set(config) - {"report_sections"}
    if unknown_top_level:
        names = ", ".join(sorted(unknown_top_level))
        raise ValueError(f"Khóa config không hợp lệ: {names}")
    return normalize_report_sections(config["report_sections"])
