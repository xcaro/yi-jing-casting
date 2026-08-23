import itertools
import unittest

from yi_jing.domain.models import Hexagram
from yi_jing.domain.rules import build_structural_analysis


def values_from_bits(bits):
    return tuple(7 if bits & (1 << index) else 8 for index in range(6))


class DerivedHexagramTests(unittest.TestCase):
    def test_known_mutual_reversed_and_opposite_structures(self):
        source = Hexagram.from_values((9, 8, 7, 6, 7, 8))
        result = build_structural_analysis(source)

        self.assertEqual(result.primary.hexagram.values, (7, 8, 7, 8, 7, 8))
        self.assertEqual(result.mutual.hexagram.values, (8, 7, 8, 7, 8, 7))
        self.assertEqual(result.reversed.hexagram.values, (8, 7, 8, 7, 8, 7))
        self.assertEqual(result.opposite.hexagram.values, (8, 7, 8, 7, 8, 7))

    def test_single_line_hexagrams_change_only_actual_moving_positions(self):
        source = Hexagram.from_values((9, 7, 8, 6, 7, 8))
        result = build_structural_analysis(source)

        self.assertEqual(
            tuple(item.changed_position for item in result.single_line_changes),
            (1, 4),
        )
        self.assertEqual(
            tuple(item.hexagram.values for item in result.single_line_changes),
            ((8, 7, 8, 8, 7, 8), (7, 7, 8, 7, 7, 8)),
        )

    def test_all_64_structures_have_metadata_and_stable_line_values(self):
        for bits in range(64):
            with self.subTest(bits=bits):
                result = build_structural_analysis(Hexagram.from_values(values_from_bits(bits)))
                for item in (
                    result.primary,
                    result.mutual,
                    result.reversed,
                    result.opposite,
                ):
                    self.assertEqual(item.hexagram.bits, item.metadata.bits)
                    self.assertTrue(set(item.hexagram.values) <= {7, 8})
                    self.assertEqual(item.lower_to_upper.source_trigram, item.metadata.lower)
                    self.assertEqual(item.lower_to_upper.target_trigram, item.metadata.upper)
                    self.assertEqual(item.upper_to_lower.source_trigram, item.metadata.upper)
                    self.assertEqual(item.upper_to_lower.target_trigram, item.metadata.lower)

    def test_all_4096_casts_produce_one_single_change_per_moving_line(self):
        for values in itertools.product((6, 7, 8, 9), repeat=6):
            result = build_structural_analysis(Hexagram.from_values(values))
            positions = tuple(
                item.changed_position for item in result.single_line_changes
            )
            expected = tuple(
                index for index, value in enumerate(values, 1) if value in (6, 9)
            )
            self.assertEqual(positions, expected)
            self.assertTrue(
                all(
                    set(item.hexagram.values) <= {7, 8}
                    for item in result.single_line_changes
                )
            )

    def test_trigram_element_relations_cover_both_directions(self):
        seen = set()
        for bits in range(64):
            result = build_structural_analysis(
                Hexagram.from_values(values_from_bits(bits))
            )
            seen.add(result.primary.lower_to_upper.relation)
            forward = result.primary.lower_to_upper
            reverse = result.primary.upper_to_lower
            self.assertEqual(forward.source_element, reverse.target_element)
            self.assertEqual(forward.target_element, reverse.source_element)
        self.assertEqual(
            seen,
            {
                "same",
                "source_generates_target",
                "target_generates_source",
                "source_controls_target",
                "target_controls_source",
            },
        )


if __name__ == "__main__":
    unittest.main()
