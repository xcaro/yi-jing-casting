import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from yi_jing.domain.models import Hexagram, LineValue
from yi_jing.infrastructure.casting import CastLineResult
from yi_jing.infrastructure.config import JsonReportConfigLoader
from yi_jing.interfaces.cli import IChingCli


class CliConfigIntegrationTests(unittest.TestCase):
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
