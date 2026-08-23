import io
import unittest
from contextlib import redirect_stdout

from yi_jing.selfcheck import main, run_self_check
from yi_jing.selfcheck_reference import METADATA_BY_BITS


class ReferenceFixtureTests(unittest.TestCase):
    def test_reference_metadata_is_complete_and_bijective(self):
        self.assertEqual(set(METADATA_BY_BITS), set(range(64)))
        self.assertEqual(
            {metadata["king_wen"] for metadata in METADATA_BY_BITS.values()},
            set(range(1, 65)),
        )
        self.assertEqual(len({metadata["name_han"] for metadata in METADATA_BY_BITS.values()}), 64)


class SelfCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = run_self_check()

    def test_all_reference_and_exhaustive_checks_pass(self):
        self.assertTrue(self.result.success, "\n".join(self.result.failures))
        self.assertEqual(self.result.calendar_passed, 1)
        self.assertEqual(self.result.probability_passed, 1)
        self.assertEqual(self.result.metadata_passed, 64)
        self.assertEqual(self.result.stable_readings_passed, 64)
        self.assertEqual(self.result.cast_combinations_passed, 4096)

    def test_command_prints_stable_summary_and_returns_success(self):
        output = io.StringIO()
        with redirect_stdout(output):
            code = main()
        self.assertEqual(code, 0)
        self.assertIn("Metadata: 64/64", output.getvalue())
        self.assertIn("Probability: 1/1", output.getvalue())
        self.assertIn("Stable readings: 64/64", output.getvalue())
        self.assertIn("Cast combinations: 4096/4096", output.getvalue())


if __name__ == "__main__":
    unittest.main()
