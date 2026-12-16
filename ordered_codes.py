"""Deterministic bounded-depth alphabetic prefix codes, Python 3.10+."""

from collections.abc import Iterable


def _count(n: int) -> None:
    if type(n) is not int or n < 0:
        raise ValueError("expected a nonnegative integer")


def balanced(size: int) -> tuple[str, ...]:
    """Optimal equal-frequency code in symbol order. A singleton uses zero bits."""
    _count(size)
    if size < 2:
        return ("",) * size
    depth = (size - 1).bit_length()
    short = (1 << depth) - size
    return tuple(
        format(i, f"0{depth - 1}b") if i < short else format(i + short, f"0{depth}b")
        for i in range(size)
    )


def optimal(weights: Iterable[int], max_bits: int) -> tuple[int, tuple[str, ...]]:
    """Return (minimum weighted length, words), never permuting the input.

    Requires positive integer frequencies. Uses an interval DP, not a
    frequency-sorted Huffman tree. Ties use the leftmost split.
    """
    _count(max_bits)
    freqs = tuple(weights)
    if any(type(w) is not int or w <= 0 for w in freqs):
        raise ValueError("frequencies must be positive integers")
    n = len(freqs)
    if n < 2:
        return 0, balanced(n)
    if max_bits < (n - 1).bit_length():
        raise ValueError("not enough words at this depth")
    if min(freqs) == max(freqs):
        words = balanced(n)
        return freqs[0] * sum(map(len, words)), words

    height = min(max_bits, n - 1)
    prefix = [0]
    for weight in freqs:
        prefix.append(prefix[-1] + weight)
    leaves = {(i, i + 1): 0 for i in range(n)}
    costs = leaves
    splits = {}
    for h in range(1, height + 1):
        cap = min(n, 1 << (h - 1))
        table = leaves.copy()
        for size in range(2, min(n, 2 * cap) + 1):
            for i in range(n - size + 1):
                j = i + size
                first, last = max(i + 1, j - cap), min(j - 1, i + cap)
                child_cost, cut = min(
                    (costs[i, k] + costs[k, j], k) for k in range(first, last + 1)
                )
                table[i, j] = prefix[j] - prefix[i] + child_cost
                splits[h, i, j] = cut
        costs = table

    words = [""] * n
    stack = [(height, 0, n, "")]
    while stack:
        h, i, j, path = stack.pop()
        if i + 1 == j:
            words[i] = path
        else:
            k = splits[h, i, j]
            stack.append((h - 1, k, j, path + "1"))
            stack.append((h - 1, i, k, path + "0"))
    return costs[0, n], tuple(words)
