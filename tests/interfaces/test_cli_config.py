import io
import json
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock

from yi_jing.domain.models import Hexagram, LineValue
from yi_jing.infrastructure.casting import CastLineResult, CoinCaster
from yi_jing.infrastructure.config import JsonReportConfigLoader
from yi_jing.interfaces.cli import IChingCli


class CliConfigIntegrationTests(unittest.TestCase):
    def test_config_edits_during_cast_take_effect_on_next_run_only(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        folder = Path(directory.name)
        config = folder / "report.json"
        config.write_text('{"report_sections":{"casting":false}}', encoding="utf-8")
        instant = datetime.fromisoformat("2026-08-22T12:00:00+07:00")
        now = Mock(return_value=instant)

        def flips():
            config.write_text('{"report_sections":{"casting":true}}', encoding="utf-8")
            yield from (False, True, False) * 12

        source = Mock()
        source.flip.side_effect = flips()
        cli = IChingCli(caster=CoinCaster(source), now=now, export_directory=folder)
        path = folder / "yi-jing-20260822-120000+0700.json"
        for run, show_casting in enumerate((False, True), 1):
            output = io.StringIO()
            cli.run(["--config", str(config), "--export", "json"], stream=output)
            facts = json.loads(path.read_text(encoding="utf-8"))["facts"]
            self.assertEqual("GIEO HÀO" in output.getvalue(), show_casting)
            self.assertEqual("casting" in facts, show_casting)
            self.assertEqual(facts["primary_hexagram"]["values"], [7] * 6)
            self.assertEqual(now.call_count, run)
            self.assertEqual(source.flip.call_count, 18 * run)
        self.assertEqual(facts["casting"][0]["coins"], [False, True, False])

    def test_custom_config_hides_casting_and_reaches_native_renderer(self):
        config = tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", suffix=".json", delete=False
        )
        with config:
            json.dump({"report_sections": {"casting": False}}, config)
        config_path = Path(config.name)
        self.addCleanup(config_path.unlink, missing_ok=True)

        cast_results = tuple(
            CastLineResult(LineValue.YOUNG_YANG, (True, False, False))
            for _ in range(6)
        )
        caster = Mock()
        caster.cast.return_value = (
            Hexagram.from_values(result.value for result in cast_results),
            cast_results,
        )
        calendar_provider = Mock()
        calendar_provider.for_timestamp.return_value = object()
        reading_builder = Mock()
        reading = Mock()
        reading.primary.values = caster.cast.return_value[0].values
        reading_builder.build.return_value = reading
        renderer = Mock()
        renderer.render.return_value = "REPORT\n"
        cli = IChingCli(
            config_loader=JsonReportConfigLoader(),
            caster=caster,
            calendar_provider=calendar_provider,
            reading_builder=reading_builder,
            renderer=renderer,
        )
        output = io.StringIO()

        cli.run(["--config", str(config_path)], stream=output)

        self.assertEqual(output.getvalue(), "REPORT\n")
        sections = renderer.render.call_args.args[1]
        self.assertFalse(sections.casting)
        self.assertTrue(sections.header)


if __name__ == "__main__":
    unittest.main()
