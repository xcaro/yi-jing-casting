from __future__ import annotations

import json
from pathlib import Path

from yi_jing.domain.config import ReportSections


DEFAULT_REPORT_CONFIG_PATH = Path(__file__).with_name("report_config.json")


def _unique_keys(pairs):
    values = {}
    for key, value in pairs:
        if key in values:
            raise ValueError(f"Khóa config bị lặp: {key}")
        values[key] = value
    return values


class JsonReportConfigLoader:
    """Load and validate report settings from a JSON document."""

    def load(self, path: str | Path = DEFAULT_REPORT_CONFIG_PATH) -> ReportSections:
        config_path = Path(path)
        try:
            with config_path.open(encoding="utf-8") as file:
                config = json.load(file, object_pairs_hook=_unique_keys)
        except OSError as exc:
            raise ValueError(f"Không đọc được file config: {config_path}") from exc
        except json.JSONDecodeError as exc:
            raise ValueError(f"JSON không hợp lệ trong file config: {config_path}") from exc

        if not isinstance(config, dict) or not isinstance(config.get("report_sections"), dict):
            raise ValueError("Config phải chứa JSON object 'report_sections'")
        unknown_top_level = set(config) - {"report_sections"}
        if unknown_top_level:
            names = ", ".join(sorted(unknown_top_level))
            raise ValueError(f"Khóa config không hợp lệ: {names}")
        return ReportSections.from_mapping(config["report_sections"])
