import unittest
from dataclasses import FrozenInstanceError

from yi_jing.domain.models import Hexagram, Line, LineValue, StemBranch


class LineValueTests(unittest.TestCase):
    def test_all_four_values_expose_domain_properties(self):
        expected = {
            6: (False, True, 7),
            7: (True, False, 7),
            8: (False, False, 8),
            9: (True, True, 8),
        }
        for value, properties in expected.items():
            line = Line(1, value)
            with self.subTest(value=value):
                self.assertEqual(
                    (line.is_yang, line.is_moving, int(line.transformed().value)),
                    properties,
                )

    def test_invalid_value_and_position_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "6, 7, 8 hoặc 9"):
            Line(1, 5)
        with self.assertRaisesRegex(ValueError, "1..6"):
            Line(0, 7)
        for position in (True, 1.0, 1.5):
            with self.subTest(position=position), self.assertRaises(ValueError):
                Line(position, 7)


class HexagramModelTests(unittest.TestCase):
    def test_values_bits_moving_positions_and_transformation(self):
        hexagram = Hexagram.from_values((6, 7, 8, 9, 7, 8))
        self.assertEqual(hexagram.values, (6, 7, 8, 9, 7, 8))
        self.assertEqual(hexagram.bits, 0b011010)
        self.assertEqual(hexagram.moving_positions, (1, 4))
        self.assertEqual(hexagram.transformed().values, (7, 7, 8, 8, 7, 8))

    def test_exactly_six_ordered_lines_are_required(self):
        with self.assertRaisesRegex(ValueError, "đúng sáu hào"):
            Hexagram.from_values((7, 8))
        with self.assertRaisesRegex(ValueError, "Sơ → Thượng"):
            Hexagram(tuple(Line(position, 7) for position in (2, 1, 3, 4, 5, 6)))

    def test_domain_values_are_immutable(self):
        line = Line(1, LineValue.YOUNG_YANG)
        with self.assertRaises(FrozenInstanceError):
            line.position = 2


class StemBranchTests(unittest.TestCase):
    def test_validation_and_text(self):
        self.assertEqual(str(StemBranch("Mậu", "Thìn")), "Mậu Thìn")
        with self.assertRaisesRegex(ValueError, "Thiên can"):
            StemBranch("Sai", "Thìn")
        with self.assertRaisesRegex(ValueError, "Địa chi"):
            StemBranch("Mậu", "Sai")


if __name__ == "__main__":
    unittest.main()
