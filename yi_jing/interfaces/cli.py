from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import Callable, Sequence, TextIO

from yi_jing.application.reading import ReadingBuilder
from yi_jing.domain.models import ReadingReport
from yi_jing.domain.probability import casting_statistics
from yi_jing.infrastructure.calendar import SwissEphemerisCalendarProvider
from yi_jing.infrastructure.casting import CoinCaster
from yi_jing.infrastructure.config import (
    DEFAULT_REPORT_CONFIG_PATH,
    JsonReportConfigLoader,
)
from yi_jing.interfaces.json_report import JsonReportRenderer
from yi_jing.interfaces.text_report import TextReportRenderer
from yi_jing.interfaces.timestamps import parse_timestamp


def build_parser(
    default_config_path: str | Path = DEFAULT_REPORT_CONFIG_PATH,
) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="./run.sh",
        description="Gieo Tam Tiền 3 đồng xu × 6 hào và lập bảng Lục Hào."
    )
    parser.add_argument(
        "--time",
        help=(
            "Thời điểm YYYY-MM-DD HH:MM:SS+07:00, tối đa 6 chữ số thập phân "
            "của giây. Mặc định là hiện tại."
        ),
    )
    parser.add_argument(
        "--day-boundary",
        choices=("zi", "midnight"),
        default="zi",
        help="Mốc đổi ngày Can Chi: zi=23:00 (mặc định), midnight=00:00.",
    )
    parser.add_argument(
        "--day-clash-policy",
        choices=("strength", "seasonal-only", "clash-only"),
        default="strength",
        help=(
            "Cách suy Ám động/Nhật phá từ Nhật xung: strength (mặc định), "
            "seasonal-only hoặc clash-only."
        ),
    )
    parser.add_argument(
        "--config",
        default=str(default_config_path),
        help="File JSON bật/tắt các section của kết quả report.",
    )
    parser.add_argument(
        "--export",
        choices=("json",),
        help=(
            "Đồng thời xuất JSON schema version 1 ra file có tên theo "
            "thời điểm gieo."
        ),
    )
    return parser


def json_export_filename(timestamp: datetime) -> str:
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        timestamp = timestamp.astimezone()
    pattern = "%Y%m%d-%H%M%S.%f%z" if timestamp.microsecond else "%Y%m%d-%H%M%S%z"
    return f"yi-jing-{timestamp.strftime(pattern)}.json"


class IChingCli:
    """Production CLI wired directly to the object-oriented application stack."""

    def __init__(
        self,
        *,
        config_loader=None,
        caster=None,
        calendar_provider=None,
        reading_builder=None,
        renderer=None,
        json_renderer=None,
        export_directory: str | Path = ".",
        now: Callable[[], datetime] | None = None,
    ) -> None:
        self.config_loader = config_loader or JsonReportConfigLoader()
        self.caster = caster or CoinCaster()
        self.calendar_provider = calendar_provider or SwissEphemerisCalendarProvider()
        self.reading_builder = reading_builder or ReadingBuilder()
        self.renderer = renderer or TextReportRenderer()
        self.json_renderer = json_renderer or JsonReportRenderer()
        self.export_directory = Path(export_directory)
        self.now = now or (lambda: datetime.now().astimezone())

    def run(
        self,
        argv: Sequence[str] | None = None,
        *,
        stream: TextIO | None = None,
    ) -> None:
        parser = build_parser()
        args = parser.parse_args(argv)
        try:
            sections = self.config_loader.load(args.config)
        except ValueError as exc:
            parser.error(str(exc))

        if args.time is not None:
            try:
                timestamp = parse_timestamp(args.time)
            except ValueError:
                parser.error(f"Thời điểm không hợp lệ: {args.time}")
        else:
            timestamp = self.now()

        try:
            calendar = self.calendar_provider.for_timestamp(
                timestamp, day_boundary=args.day_boundary
            )
        except (ValueError, OverflowError) as exc:
            parser.error(str(exc))

        hexagram, cast_results = self.caster.cast()
        output = stream if stream is not None else sys.stdout
        reading = self.reading_builder.build(
            hexagram, calendar, args.day_clash_policy
        )
        report = ReadingReport(reading, cast_results, casting_statistics())
        text_report = self.renderer.render(report, sections)
        if args.export == "json":
            export_path = self.export_directory / json_export_filename(timestamp)
            try:
                export_path.write_text(
                    self.json_renderer.render(report, sections), encoding="utf-8"
                )
            except OSError as exc:
                parser.error(f"Không ghi được file export: {export_path}: {exc}")
        print(text_report, end="", file=output)


def main(argv: Sequence[str] | None = None) -> None:
    return IChingCli().run(argv)


if __name__ == "__main__":
    main()
