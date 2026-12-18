import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


LAUNCHER = Path(__file__).resolve().parents[2] / "run.sh"


@unittest.skipUnless(os.name == "posix" and os.environ.get("UV"), "Run with uv run on POSIX")
class LauncherTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="yi jing ")
        self.addCleanup(directory.cleanup)
        self.cwd = Path(directory.name)

    def launch(self, *args):
        return subprocess.run(
            [LAUNCHER, *args],
            cwd=self.cwd,
            env={**os.environ, "UV_OFFLINE": "1"},
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_relative_config_and_json_export_use_callers_directory(self):
        # A module in the caller's directory must not shadow the project.
        (self.cwd / "yi_jing.py").write_text("raise SystemExit(99)", encoding="utf-8")
        config = self.cwd / "cấu hình.json"
        config.write_text('{"report_sections":{"casting":false}}', encoding="utf-8")
        result = self.launch(
            "--config", config.name,
            "--time", "2026-02-04 03:02:07.929000+07:00",
            "--export", "json",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Lập Xuân", result.stdout)
        path = self.cwd / "yi-jing-20260204-030207.929000+0700.json"
        facts = json.loads(path.read_text(encoding="utf-8"))["facts"]
        self.assertNotIn("casting", facts)
        self.assertEqual(facts["calendar"]["current_term"], "Lập Xuân")

    def test_invalid_arguments_propagate_exit_code_without_export(self):
        result = self.launch("--time", "invalid", "--export", "json")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("Thời điểm không hợp lệ", result.stderr)
        self.assertFalse(list(self.cwd.glob("*.json")))
