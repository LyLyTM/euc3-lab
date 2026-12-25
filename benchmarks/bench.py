"""Benchmark tables for euc3-lab (exact integers / Fractions).

Run:  python3 -m benchmarks.bench
"""

import random
import time
from collections import Counter
from fractions import Fraction

from euc3lab.core import (
    census,
    euc3,
    euc3_fast,
    p_triples_upto,
    permutation_report,
    predicate,
    predecessors,
    reverse_levels,
    tribonacci,
    variant_census,
)


def dec(x):
    return f"{float(x):.4f}"


def table1():
    print("== 1. Census: zero patterns, P rate, steps ==")
    print("M    total    {2}     {1}     {1,2}=P  P rate  avg steps  max")
    for M in (10, 20, 30, 40, 50):
        r = census(M)
        z = r["zero_patterns"]
        print(f"{M:<4d} {r['total']:<8d} {z[(2,)]:<7d} {z[(1,)]:<7d} "
              f"{z[(1, 2)]:<8d} {dec(r['p_rate'])}  "
              f"{dec(r['avg_steps']):>9s}  {r['max_steps']}")
    print("first coordinate never vanishes; {2} is exactly 2x {1}")


def table2():
    print("\n== 2. Final survivors over gcd (M=50) ==")
    r = census(50)
    print("first entry equals gcd:", r["first_eq_gcd"], "/", r["total"],
          dec(Fraction(r["first_eq_gcd"], r["total"])))
    print("sorted nonzero finals / gcd, most common:")
    for ratio, n in r["final_ratio"].most_common(10):
        print(f"  {ratio}: {n}")
    print("steps histogram tail (steps: count):",
          sorted(r["steps_hist"].items())[-8:])


def table3():
    print("\n== 3. Reverse tree of (1,0,0): full ternary, Tribonacci max ==")
    print("depth  count   3^(d-1)  min maxcoord  max maxcoord  T_{d+2}  "
          "min sum  max sum")
    for d, lv in enumerate(reverse_levels(1, 11)):
        print(f"{d:<6d} {len(lv):<7d} {3 ** (d - 1) if d else 1:<8d} "
              f"{min(max(v) for v in lv):<13d} "
              f"{max(max(v) for v in lv):<13d} {tribonacci(d + 2):<8d} "
              f"{min(sum(v) for v in lv):<8d} {max(sum(v) for v in lv)}")


def table4():
    print("\n== 4. P-triple count growth (primitive, h=1) ==")
    print("M     count   count/M^2")
    for M in (10, 20, 30, 50, 100, 200):
        n = len(p_triples_upto(M, 1))
        print(f"{M:<5d} {n:<7d} {n / M ** 2:.4f}")
    print("super-quadratic: ratio keeps growing (log-like)")


def table5():
    print("\n== 5. Permutation asymmetry (distinct entries, M=20) ==")
    r = permutation_report(20)
    print("unordered triples:", r["total"],
          " outcome depends on order:", r["order_matters"],
          dec(Fraction(r["order_matters"], r["total"])))
    print("P count by rank pattern (positions sorted by value):")
    for rank, n in sorted(r["p_by_rank"].items()):
        print(f"  {rank}: {n}")


def table6():
    print("\n== 6. Tribonacci triples (T_n, T_{n+1}, T_{n+2}) ==")
    print("n   triple              final        steps")
    for n in range(2, 15):
        v = (tribonacci(n), tribonacci(n + 1), tribonacci(n + 2))
        f, s, _ = euc3(v)
        print(f"{n:<3d} {str(v):<19s} {str(f):<12s} {s}")


def table7():
    print("\n== 7. Quotient family: P((h,x,x),h) iff h | x, steps x/h ==")
    for h in (1, 3, 7):
        row = []
        for x in range(1, 31):
            row.append("P" if predicate((h, x, x), h) else ".")
        print(f"h={h}: {''.join(row)}  (x=1..30)")
    print("Tribonacci quotients q: (1,q,q) steps = q for q in",
          [tribonacci(n) for n in range(3, 11)])


def table8():
    print("\n== 8. Accelerated batching vs naive ==")
    bad = sum(1 for a in range(1, 41) for b in range(1, 41)
              for c in range(1, 41)
              if euc3((a, b, c))[:2] != euc3_fast((a, b, c))[:2])
    print("census M=40 mismatches:", bad)
    hist = Counter(euc3_fast((a, b, c))[2]
                   for a in range(1, 51) for b in range(1, 51)
                   for c in range(1, 51))
    print("batch-count histogram M=50:", sorted(hist.items()))
    rng = random.Random(20261225)
    worst = 0
    for _ in range(2000):
        v = tuple(rng.randint(1, 10 ** 9) for _ in range(3))
        worst = max(worst, euc3_fast(v)[2])
    print("max batches over 2000 random triples <= 1e9:", worst)
    print("(1,10^9,10^9):", euc3_fast((1, 10 ** 9, 10 ** 9)))


def table9():
    print("\n== 9. Tie-breaking and ablations (M=30) ==")
    base = census(30)
    print(f"left (Euc3):  zero={base['zero_patterns']} "
          f"P={base['p_count']} avg steps={dec(base['avg_steps'])}")
    for mode in ("right", "one", "max", "all"):
        r = variant_census(30, mode)
        print(f"{mode:<13s} zero={r['zero_patterns']} "
              f"P-like={r['p_like']} avg steps={dec(r['avg_steps'])}")


def table10():
    print("\n== 10. Reverse = forward, sequence encoding ==")
    fwd = {(a, b, c) for a in range(1, 26) for b in range(1, 26)
           for c in range(1, 26) if predicate((a, b, c), 1)}
    print("P triples max<=25: forward", len(fwd),
          " reverse", len(p_triples_upto(25, 1)),
          " equal:", fwd == p_triples_upto(25, 1))
    levels = reverse_levels(1, 7)
    lv = levels[7]
    print("depth 7: nodes", len(lv),
          " distinct chosen-index sequences",
          len({euc3(v)[2] for v in lv}),
          " last index always 0:",
          all(euc3(v)[2][-1] == 0 for v in lv))
    print("predecessor counts at depth 6:",
          Counter(len(predecessors(v)) for v in levels[6]))


def main():
    t0 = time.time()
    for fn in (table1, table2, table3, table4, table5, table6, table7,
               table8, table9, table10):
        fn()
    print(f"\nall tables in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
