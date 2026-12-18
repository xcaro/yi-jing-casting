import io
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock, patch

from yi_jing.domain.config import ReportSections
from yi_jing.domain.models import Hexagram, LineValue
from yi_jing.infrastructure.casting import CastLineResult
from yi_jing.interfaces.cli import IChingCli, json_export_filename


class IChingCliTests(unittest.TestCase):
    def setUp(self):
        self.sections = ReportSections()
        self.config_loader = Mock()
        self.config_loader.load.return_value = self.sections
        self.caster = Mock()
        results = tuple(
            CastLineResult(LineValue.YOUNG_YANG, (True, False, False))
            for _ in range(6)
        )
        self.hexagram = Hexagram.from_values(result.value for result in results)
        self.caster.cast.return_value = self.hexagram, results
        self.calendar = object()
        self.calendar_provider = Mock()
        self.calendar_provider.for_timestamp.return_value = self.calendar
        self.reading = Mock()
        self.reading.primary.values = self.hexagram.values
        self.reading_builder = Mock()
        self.reading_builder.build.return_value = self.reading
        self.renderer = Mock()
        self.renderer.render.return_value = "REPORT\n"
        self.json_renderer = Mock()
        self.json_renderer.render.return_value = '{"schema_version": 1}\n'
        self.export_temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.export_temp.cleanup)
        self.export_directory = Path(self.export_temp.name)
        self.cli = IChingCli(
            config_loader=self.config_loader,
            caster=self.caster,
            calendar_provider=self.calendar_provider,
            reading_builder=self.reading_builder,
            renderer=self.renderer,
            json_renderer=self.json_renderer,
            export_directory=self.export_directory,
        )

    def test_casting_data_reaches_renderer_as_structured_report(self):
        output = io.StringIO()
        self.cli.run([], stream=output)
        self.assertEqual(output.getvalue(), "REPORT\n")
        report = self.renderer.render.call_args.args[0]
        self.assertEqual(report.reading, self.reading)
        self.assertEqual(report.casting, self.caster.cast.return_value[1])

    def test_zi_boundary_and_strength_policy_are_defaults(self):
        timestamp = "2026-08-22 23:30:00+07:00"
        self.cli.run(["--time", timestamp], stream=io.StringIO())

        expected_dt = datetime.fromisoformat(timestamp)
        self.calendar_provider.for_timestamp.assert_called_once_with(
            expected_dt, day_boundary="zi"
        )
        self.reading_builder.build.assert_called_once_with(
            self.hexagram, self.calendar, "strength"
        )
        report = self.renderer.render.call_args.args[0]
        self.assertEqual(report.reading, self.reading)
        self.renderer.render.assert_called_once_with(report, self.sections)

    def test_json_export_keeps_text_output_and_overwrites_timestamp_file(self):
        timestamp = "2026-08-22 23:30:00+07:00"
        export_path = self.export_directory / "yi-jing-20260822-233000+0700.json"
        export_path.write_text("old content", encoding="utf-8")
        output = io.StringIO()
        self.cli.run(["--time", timestamp, "--export", "json"], stream=output)
        self.renderer.render.assert_called_once()
        report = self.json_renderer.render.call_args.args[0]
        self.json_renderer.render.assert_called_once_with(report, self.sections)
        self.assertEqual(output.getvalue(), "REPORT\n")
        self.assertEqual(
            export_path.read_text(encoding="utf-8"), '{"schema_version": 1}\n'
        )

    def test_json_export_filename_uses_cast_timestamp_and_timezone(self):
        timestamp = datetime.fromisoformat("2026-08-22 23:30:45+07:00")
        self.assertEqual(
            json_export_filename(timestamp),
            "yi-jing-20260822-233045+0700.json",
        )

    def test_failed_export_reports_error_before_printing_text(self):
        self.cli.export_directory = self.export_directory / "missing"
        output = io.StringIO()
        with (
            patch("sys.stderr", new_callable=io.StringIO) as stderr,
            self.assertRaises(SystemExit) as error,
        ):
            self.cli.run(["--export", "json"], stream=output)
        self.assertEqual(error.exception.code, 2)
        self.assertIn("Không ghi được file export", stderr.getvalue())
        self.renderer.render.assert_called_once()
        self.json_renderer.render.assert_called_once()
        self.assertEqual(output.getvalue(), "")
        self.assertFalse(self.cli.export_directory.exists())

    def test_interrupted_cast_propagates_without_printing_or_replacing_export(self):
        timestamp = "2026-08-22T23:30:00+07:00"
        path = self.export_directory / "yi-jing-20260822-233000+0700.json"
        path.write_text("previous", encoding="utf-8")
        self.caster.cast.side_effect = KeyboardInterrupt
        output = io.StringIO()
        with self.assertRaises(KeyboardInterrupt):
            self.cli.run(["--time", timestamp, "--export", "json"], stream=output)
        self.reading_builder.build.assert_not_called()
        self.assertEqual(output.getvalue(), "")
        self.assertEqual(path.read_text(encoding="utf-8"), "previous")

    def test_distinct_instants_in_the_same_second_have_distinct_export_paths(self):
        before = datetime.fromisoformat("2026-02-04T03:02:07.928000+07:00")
        after = before + timedelta(milliseconds=1)
        self.assertNotEqual(json_export_filename(before), json_export_filename(after))

    def test_midnight_boundary_can_be_selected(self):
        timestamp = "2026-08-22 23:30:00+07:00"
        self.cli.run(
            ["--time", timestamp, "--day-boundary", "midnight"],
            stream=io.StringIO(),
        )
        self.calendar_provider.for_timestamp.assert_called_once_with(
            datetime.fromisoformat(timestamp), day_boundary="midnight"
        )

    def test_day_clash_policy_can_be_selected(self):
        self.cli.run(["--day-clash-policy", "clash-only"], stream=io.StringIO())
        self.reading_builder.build.assert_called_once_with(
            self.hexagram, self.calendar, "clash-only"
        )

    def test_injected_current_time_is_used_when_time_is_omitted(self):
        now = datetime(2026, 8, 22, 12, tzinfo=timezone(timedelta(hours=7)))
        cli = IChingCli(
            config_loader=self.config_loader,
            caster=self.caster,
            calendar_provider=self.calendar_provider,
            reading_builder=self.reading_builder,
            renderer=self.renderer,
            now=lambda: now,
        )
        cli.run([], stream=io.StringIO())
        self.calendar_provider.for_timestamp.assert_called_once_with(
            now, day_boundary="zi"
        )

    def test_invalid_time_is_reported_before_casting(self):
        with (
            patch("sys.stderr", new_callable=io.StringIO) as error_output,
            self.assertRaises(SystemExit) as error,
        ):
            self.cli.run(["--time", "not-a-timestamp"], stream=io.StringIO())
        self.assertEqual(error.exception.code, 2)
        self.assertIn("Thời điểm không hợp lệ", error_output.getvalue())
        self.caster.cast.assert_not_called()

    def test_ambiguous_or_lossy_timestamps_are_rejected(self):
        for timestamp in (
            "", "2026-02-04+07:00", "2026-02-04T03:02:00+07:60",
            "2026-02-04T03:02:07.9283889+07:00",
        ):
            with self.subTest(timestamp=timestamp), patch("sys.stderr", new_callable=io.StringIO):
                with self.assertRaises(SystemExit) as error:
                    self.cli.run(["--time", timestamp], stream=io.StringIO())
                self.assertEqual(error.exception.code, 2)
        self.caster.cast.assert_not_called()

    def test_invalid_config_is_reported_before_casting(self):
        self.config_loader.load.side_effect = ValueError("Không đọc được file config")
        with (
            patch("sys.stderr", new_callable=io.StringIO) as error_output,
            self.assertRaises(SystemExit) as error,
        ):
            self.cli.run([], stream=io.StringIO())
        self.assertEqual(error.exception.code, 2)
        self.assertIn("Không đọc được", error_output.getvalue())
        self.caster.cast.assert_not_called()

    def test_calendar_failure_is_reported_before_casting(self):
        self.calendar_provider.for_timestamp.side_effect = ValueError("Lỗi lịch")
        with (
            patch("sys.stderr", new_callable=io.StringIO) as error_output,
            self.assertRaises(SystemExit) as error,
        ):
            self.cli.run(["--time", "3200-01-01T12:00:00+07:00"])
        self.assertEqual(error.exception.code, 2)
        self.assertIn("Lỗi lịch", error_output.getvalue())
        self.caster.cast.assert_not_called()


if __name__ == "__main__":
    unittest.main()
