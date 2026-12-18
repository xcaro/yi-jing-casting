import itertools
import math
import unittest
from collections import Counter
from fractions import Fraction

from yi_jing.domain.models import CastLineResult, LineValue, RationalProbability
from yi_jing.domain.probability import casting_statistics


class CastingProbabilityTests(unittest.TestCase):
    def test_all_18_coin_outcomes_match_the_exact_distribution(self):
        # Keep repetitions. Different triples with the same sum are equally
        # likely outcomes and must each contribute to the counts.
        totals = [sum(coins) for coins in itertools.product((2, 3), repeat=3)]
        moving_counts = Counter()
        primary_counts = Counter()
        for values in itertools.product(totals, repeat=6):
            moving_counts[values.count(6) + values.count(9)] += 1
            primary_counts[tuple(value % 2 for value in values)] += 1
        stats = casting_statistics()
        self.assertEqual(len(primary_counts), 64)
        for count in primary_counts.values():
            self.assertEqual(RationalProbability(count, 2**18), stats.primary_hexagram)
        for item in stats.moving_line_counts:
            observed = RationalProbability(moving_counts[item.count], 2**18)
            self.assertEqual(item.probability, observed)
            self.assertEqual(Fraction(observed.decimal), Fraction(moving_counts[item.count], 2**18))

    def test_eight_coin_outcomes_match_exact_line_probabilities(self):
        observed = Counter(
            6 + sum(coins)
            for coins in itertools.product((False, True), repeat=3)
        )
        statistics = casting_statistics()
        actual = {
            int(item.value): Fraction(
                item.probability.numerator, item.probability.denominator
            )
            for item in statistics.line_values
        }
        expected = {value: Fraction(count, 8) for value, count in observed.items()}
        self.assertEqual(actual, expected)

    def test_moving_line_count_is_exact_binomial_distribution(self):
        statistics = casting_statistics()
        actual = {
            item.count: Fraction(
                item.probability.numerator, item.probability.denominator
            )
            for item in statistics.moving_line_counts
        }
        expected = {
            count: Fraction(math.comb(6, count) * 3 ** (6 - count), 4**6)
            for count in range(7)
        }
        self.assertEqual(actual, expected)
        self.assertEqual(sum(actual.values()), 1)
        self.assertEqual(statistics.no_moving_lines, RationalProbability(729, 4096))
        self.assertEqual(
            statistics.at_least_one_moving_line,
            RationalProbability(3367, 4096),
        )
        self.assertEqual(statistics.moving_line, RationalProbability(1, 4))
        self.assertEqual(statistics.primary_hexagram, RationalProbability(1, 64))

    def test_cast_audit_validates_coin_faces_and_total(self):
        result = CastLineResult(LineValue.YOUNG_YANG, (True, False, False))
        self.assertEqual(result.value, LineValue.YOUNG_YANG)
        with self.assertRaisesRegex(ValueError, "ba mặt"):
            CastLineResult(7, (True, False))
        with self.assertRaisesRegex(ValueError, "không khớp"):
            CastLineResult(9, (True, False, False))

    def test_probabilities_are_reduced_and_bounded(self):
        self.assertEqual(RationalProbability(2, 8), RationalProbability(1, 4))
        with self.assertRaisesRegex(ValueError, "không âm"):
            RationalProbability(-1, 4)
        with self.assertRaisesRegex(ValueError, "lớn hơn"):
            RationalProbability(5, 4)


if __name__ == "__main__":
    unittest.main()
