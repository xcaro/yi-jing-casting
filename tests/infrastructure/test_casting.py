import unittest

from yi_jing.infrastructure.casting import CoinCaster


class FixedCoinSource:
    def __init__(self, flips):
        self.flips = iter(flips)

    def flip(self):
        return next(self.flips)


class CoinCasterTests(unittest.TestCase):
    def test_injected_coin_source_makes_casting_deterministic(self):
        flips = [False] * 3 + [True] * 15
        hexagram, results = CoinCaster(FixedCoinSource(flips)).cast()
        self.assertEqual(hexagram.values, (6, 9, 9, 9, 9, 9))
        self.assertEqual(results[0].coins, (False, False, False))
        self.assertEqual(results[-1].coins, (True, True, True))


if __name__ == "__main__":
    unittest.main()
