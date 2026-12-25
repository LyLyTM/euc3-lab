import random
import unittest
from fractions import Fraction
from math import gcd

from euc3lab.core import (
    census,
    euc3,
    euc3_fast,
    p_triples_upto,
    permutation_report,
    predicate,
    predecessors,
    reverse_levels,
    step,
    tribonacci,
    variant,
    variant_census,
    zero_pattern,
)


class TestEuc3(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(euc3((1, 1, 1)), ((1, 0, 0), 1, (0,)))
        self.assertEqual(euc3((2, 3, 4))[:2], ((1, 0, 0), 3))
        self.assertEqual(euc3((4, 6, 9))[:2], ((2, 0, 1), 3))
        self.assertEqual(step((5, 5, 9)), ((5, 0, 4), 0))
        self.assertEqual(step((9, 5, 5)), ((4, 5, 0), 1))

    def test_predicate(self):
        self.assertTrue(predicate((1, 7, 7), 1))
        self.assertTrue(predicate((3, 9, 9), 3))
        self.assertFalse(predicate((3, 10, 10), 3))
        self.assertFalse(predicate((1, 7, 7), 2))

    def test_zero_patterns_census(self):
        # First coordinate never vanishes; patterns are exactly
        # {2}, {1}, {1,2} with {2} exactly twice {1} (mirror pairs
        # b<->c swap the two single-zero patterns).
        r = census(30)
        self.assertEqual(r["zero_patterns"],
                         {(2,): 16734, (1,): 8367, (1, 2): 1899})
        self.assertEqual(r["p_count"], 1899)

    def test_gcd_preserved_and_scaling(self):
        for a in range(1, 21):
            for b in range(1, 21):
                for c in range(1, 21):
                    f, s, _ = euc3((a, b, c))
                    self.assertEqual(gcd(gcd(f[0], f[1]), f[2]),
                                     gcd(gcd(a, b), c))
                    f3, s3, _ = euc3((3 * a, 3 * b, 3 * c))
                    self.assertEqual(f3, tuple(3 * x for x in f))
                    self.assertEqual(s3, s)

    def test_p_implies_h_is_gcd(self):
        for v in p_triples_upto(40, h=2):
            self.assertEqual(gcd(gcd(*v[:2]), v[2]), 2)
            self.assertTrue(predicate(v, 2))

    def test_max_steps(self):
        r = census(30)
        self.assertEqual(r["max_steps"], 30)
        self.assertEqual(sorted(r["max_triples"]),
                         [(1, 30, 30), (30, 1, 30), (30, 30, 1)])
        for v in r["max_triples"]:
            self.assertTrue(predicate(v, 1))

    def test_avg_steps_exact(self):
        r = census(10)
        self.assertEqual(r["p_count"], 145)
        self.assertEqual(r["p_rate"], Fraction(145, 1000))

    def test_fast_equivalence_census(self):
        for a in range(1, 36):
            for b in range(1, 36):
                for c in range(1, 36):
                    self.assertEqual(euc3((a, b, c))[:2],
                                     euc3_fast((a, b, c))[:2])

    def test_fast_equivalence_random_large(self):
        rng = random.Random(20261225)
        for _ in range(500):
            v = tuple(rng.randint(1, 10 ** 7) for _ in range(3))
            self.assertEqual(euc3(v)[:2], euc3_fast(v)[:2])

    def test_fast_batches(self):
        self.assertEqual(euc3_fast((1, 10 ** 9, 10 ** 9)),
                         ((1, 0, 0), 10 ** 9, 1))
        # Batch count stays tiny on the M=50 census.
        worst = max(euc3_fast((a, b, c))[2]
                    for a in range(1, 51) for b in range(1, 51)
                    for c in range(1, 51))
        self.assertEqual(worst, 7)

    def test_predecessors(self):
        self.assertEqual(predecessors((1, 0, 0)), [(1, 1, 1)])
        self.assertEqual(sorted(predecessors((1, 1, 1))),
                         [(1, 2, 2), (2, 1, 2), (2, 2, 1)])
        for v in [(2, 0, 1), (3, 1, 0), (1, 4, 2)]:
            for w in predecessors(v):
                self.assertEqual(step(w)[0], v)

    def test_reverse_tree_full_ternary(self):
        levels = reverse_levels(1, 8)
        for d in range(1, 9):
            self.assertEqual(len(levels[d]), 3 ** (d - 1))
        # No collisions between levels, every node has 3 predecessors
        # once positive, sequences are all distinct.
        seen = set()
        for lv in levels[1:]:
            self.assertFalse(seen & lv)
            seen |= lv
        for v in levels[6]:
            self.assertEqual(len(predecessors(v)), 3)
        seqs = {euc3(v)[2] for v in levels[6]}
        self.assertEqual(len(seqs), len(levels[6]))

    def test_reverse_growth_tribonacci(self):
        levels = reverse_levels(1, 10)
        for d, lv in enumerate(levels):
            self.assertEqual(max(max(v) for v in lv), tribonacci(d + 2)
                             if d >= 1 else 1)
            if d >= 1:
                self.assertEqual(min(max(v) for v in lv), d)
                self.assertEqual(min(sum(v) for v in lv), 2 * d + 1)

    def test_reverse_equals_forward(self):
        fwd = {(a, b, c) for a in range(1, 26) for b in range(1, 26)
               for c in range(1, 26) if predicate((a, b, c), 1)}
        self.assertEqual(p_triples_upto(25, 1), fwd)
        self.assertEqual(len(fwd), 895)

    def test_p_count_growth(self):
        self.assertEqual(len(p_triples_upto(50, 1)), 4678)
        self.assertEqual(len(p_triples_upto(100, 1)), 25348)

    def test_tribonacci_values(self):
        self.assertEqual([tribonacci(n) for n in range(12)],
                         [0, 0, 1, 1, 2, 4, 7, 13, 24, 44, 81, 149])

    def test_tribonacci_triples(self):
        self.assertEqual(euc3((13, 24, 44))[:2], ((1, 0, 8), 9))
        self.assertEqual(euc3((24, 44, 81))[:2], ((4, 0, 17), 7))
        for n in range(2, 13):
            v = (tribonacci(n), tribonacci(n + 1), tribonacci(n + 2))
            f, _, _ = euc3(v)
            self.assertEqual(zero_pattern(f), (1,))

    def test_quotient_family_divisibility(self):
        # P((h, x, x), h) holds iff h divides x; steps = x/h.
        for h in range(1, 8):
            for x in range(1, 60):
                self.assertEqual(predicate((h, x, x), h), x % h == 0)
                if x % h == 0:
                    self.assertEqual(euc3((h, x, x))[1], x // h)

    def test_permutation_asymmetry(self):
        r = permutation_report(20)
        self.assertEqual(r["total"], 6840)
        self.assertEqual(r["order_matters"], 6264)
        # Yet P counts per rank pattern are exactly equal.
        self.assertEqual(set(r["p_by_rank"].values()), {576})
        self.assertEqual(len(r["p_by_rank"]), 6)

    def test_tie_right_mirror(self):
        r = census(30, tie="right")
        self.assertEqual(r["zero_patterns"],
                         {(0,): 16734, (1,): 8367, (0, 1): 1899})
        self.assertEqual(r["p_count"], 0)

    def test_variants(self):
        one = variant_census(30, "one")
        self.assertEqual(one["p_like"], 0)
        self.assertEqual(set(one["zero_patterns"]), {(1,), (2,)})
        self.assertGreater(one["avg_steps"], census(30)["avg_steps"])
        for mode in ("max", "all"):
            r = variant_census(20, mode)
            self.assertEqual(r["avg_steps"], Fraction(1, 1))
        self.assertEqual(variant((5, 5, 5), "all")[0], (0, 0, 0))

    def test_first_coordinate_positive(self):
        for a in range(1, 26):
            for b in range(1, 26):
                for c in range(1, 26):
                    self.assertGreater(euc3((a, b, c))[0][0], 0)

    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            euc3((0, 1, 1))
        with self.assertRaises(ValueError):
            euc3((1, 2))


if __name__ == "__main__":
    unittest.main()
