# ordered-prefix-codes

Create a binary prefix code whose words sort in the same order as your
symbols. Use it for ordered keys or an ordered menu where some choices
are much more frequent. The frequency table is **never re-sorted**.

Pure Python 3.10+, no additional packages. Copy `ordered_codes.py` alongside
your code.

```python
from ordered_codes import balanced, optimal

symbols = ["amber", "blue", "cyan"]
cost, words = optimal([3, 7, 11], max_bits=2)
assert dict(zip(symbols, words)) == {"amber": "00", "blue": "01", "cyan": "1"}
assert cost == 31  # 3*2 + 7*2 + 11*1

# Fast path for a large, equally frequent alphabet.
assert balanced(5) == ("00", "01", "10", "110", "111")
```

## Choosing a function

* `balanced(size)` returns a tuple of codewords with optimal equal-frequency
  total length. It uses the two adjacent depths of a nearly complete tree,
  putting shorter leaves first. Output takes O(n log n) bits.
* `optimal(weights, max_bits)` returns an integer cost and a tuple of
  words. It minimizes the weighted sum of lengths under a hard depth cap.
  Frequencies must be positive integers. Insufficient depth and invalid
  values raise `ValueError`. Ties use the leftmost feasible optimal split
  except on the equal-weight fast path.
* An empty alphabet yields no words. A singleton uses the empty word:
  its repetition count must be known separately. This is a codebook
  builder, not a framed bitstream format.

## How the optimizer works

Positive frequencies mean that contracting unary nodes cannot hurt,
so the search can use full binary trees. Each subtree covers a contiguous
interval of symbols. For every height budget, split each interval at every
boundary where both children fit in the preceding height budget. Minimize
the two child costs, then add the interval's total weight for descending
one edge. Remember split points to recover the actual words.

For unequal frequencies this direct reference algorithm takes
O(h n³) arithmetic operations and O(h n²) storage in the worst case,
where h = min(max_bits, n−1). It favors clear exact results on small
alphabets over throughput. Costs use Python integers without rounding.

## Tests

```sh
python -B -m unittest -v
```

An independent oracle considers aligned address placements with gaps,
rather than tree splits. It checks 6,693 combinations of ordered weights
from {1, 3, 7}, alphabet sizes 1–7 and every feasible bit limit through 4.
Other tests cover equal weights through size 256, large integer costs,
ordering, depth limits, and invalid inputs.

MIT licensed.
