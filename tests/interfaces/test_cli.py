import io
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, patch

from yi_jing.domain.config import ReportSections
from yi_jing.domain.models import Hexagram, LineValue
from yi_jing.infrastructure.casting import CastLineResult
from yi_jing.interfaces.cli import IChingCli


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
        self.reading = object()
        self.reading_builder = Mock()
        self.reading_builder.build.return_value = self.reading
        self.renderer = Mock()
        self.renderer.render.return_value = "REPORT\n"
        self.cli = IChingCli(
            config_loader=self.config_loader,
            caster=self.caster,
            calendar_provider=self.calendar_provider,
            reading_builder=self.reading_builder,
            renderer=self.renderer,
        )

    def test_casting_section_has_an_empty_line_before_it(self):
        output = io.StringIO()
        self.cli.run([], stream=output)
        self.assertTrue(output.getvalue().startswith("\nGIEO HÀO"))
        self.assertTrue(output.getvalue().endswith("REPORT\n"))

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
        self.renderer.render.assert_called_once_with(self.reading, self.sections)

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


if __name__ == "__main__":
    unittest.main()
