import unittest
from functools import lru_cache
from itertools import product

from ordered_codes import balanced, optimal


def enumerate_addresses(weights, height):
    """Independent exact oracle: all legal aligned placements, including gaps."""
    size = 1 << height

    @lru_cache(None)
    def visit(i, first):
        if i == len(weights):
            return 0
        best = float("inf")
        for depth in range(height + 1):
            width = 1 << (height - depth)
            for address in range(first, size - width + 1):
                if address % width == 0:
                    best = min(best, weights[i] * depth + visit(i + 1, address + width))
        return best

    return visit(0, 0)


class OrderedCodes(unittest.TestCase):
    def check_code(self, weights, height):
        score, words = optimal(iter(weights), height)
        self.assertEqual(len(words), len(weights))
        for word in words:
            self.assertTrue(set(word) <= {"0", "1"})
            self.assertLessEqual(len(word), height)
        for a, b in zip(words, words[1:]):
            self.assertLess(a, b)
            self.assertFalse(b.startswith(a))
        self.assertEqual(score, sum(w * len(s) for w, s in zip(weights, words)))
        return score

    def test_all_short_weight_lists(self):
        cases = 0
        for size in range(1, 8):
            for height in range((size - 1).bit_length(), 5):
                for weights in product((1, 3, 7), repeat=size):
                    self.assertEqual(self.check_code(weights, height),
                                     enumerate_addresses(weights, height))
                    cases += 1
        self.assertEqual(cases, 6693)

    def test_balanced(self):
        for n in range(1, 257):
            words = balanced(n)
            depth = (n - 1).bit_length()
            self.assertEqual(sum(map(len, words)), (depth + 1) * n - (1 << depth))
            self.assertEqual(optimal([1] * n, depth)[1], words)
            self.check_code([1] * n, depth)

    def test_large_integers_and_height(self):
        f = 10**150
        self.assertEqual(optimal([f, 3 * f, 8 * f], 10**6),
                         (16 * f, ("00", "01", "1")))

    def test_order_and_depth(self):
        self.assertEqual(optimal([3, 7, 11], 2), (31, ("00", "01", "1")))
        self.assertEqual(optimal([3, 11, 7], 2)[0], 35)
        self.assertLess(self.check_code([20, 3, 2, 1], 3), self.check_code([20, 3, 2, 1], 2))

    def test_empty_singleton(self):
        self.assertEqual(optimal([], 0), (0, ()))
        self.assertEqual(optimal([42], 0), (0, ("",)))

    def test_rejected_inputs(self):
        for bad in (-1, 0.5, True, "2"):
            with self.assertRaises(ValueError):
                balanced(bad)
            with self.assertRaises(ValueError):
                optimal([1], bad)
            with self.assertRaises(ValueError):
                optimal([bad], 3)
        with self.assertRaises(ValueError):
            optimal([0, 1], 2)
        with self.assertRaises(ValueError):
            optimal([1, 3, 2, 4, 7], 2)


if __name__ == "__main__":
    unittest.main()
