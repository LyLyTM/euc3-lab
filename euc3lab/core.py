"""Exact laboratory for the ternary Euclidean algorithm Euc3.

Euc3 (Mansutti--Starchak, arXiv:2612.41401, abstract only): given a
triple v of positive integers, repeatedly subtract the smallest entry
from the other two (ties broken by choosing the leftmost minimum)
until an entry becomes zero.  P_Euc3(v, h) holds exactly when Euc3
returns (h, 0, 0) on input v.

Everything here is exact integer / Fraction arithmetic, standard
library only.  The word-equation length abstraction and the
Presburger-definability proof of the paper are NOT reproduced; this
lab studies the algorithm itself: final forms, the predicate P, the
reverse (predecessor) tree, Tribonacci growth, tie-breaking,
permutation asymmetry, an accelerated quotient version, and ablations.
"""

from collections import Counter
from fractions import Fraction
from itertools import permutations
from math import gcd


def _check(v):
    v = tuple(v)
    if len(v) != 3 or any(not isinstance(x, int) or x <= 0 for x in v):
        raise ValueError("need a triple of positive integers")
    return v


def argmin_index(v, tie="left"):
    m = min(v)
    idx = [i for i, x in enumerate(v) if x == m]
    return idx[0] if tie == "left" else idx[-1]


def step(v, tie="left"):
    """One Euc3 step.  Returns (new_triple, chosen_index)."""
    v = list(v)
    i = argmin_index(v, tie)
    m = v[i]
    for j in range(3):
        if j != i:
            v[j] -= m
    return tuple(v), i


def euc3(v, tie="left"):
    """Run Euc3.  Returns (final_triple, steps, chosen_index_sequence)."""
    v = _check(v)
    seq = []
    while all(x > 0 for x in v):
        v, i = step(v, tie)
        seq.append(i)
    return v, len(seq), tuple(seq)


def predicate(v, h):
    """P_Euc3(v, h): Euc3(v) returns exactly (h, 0, 0)."""
    return euc3(v)[0] == (h, 0, 0)


def zero_pattern(final):
    return tuple(i for i, x in enumerate(final) if x == 0)


def euc3_fast(v):
    """Accelerated Euc3: batch consecutive steps with the same chosen
    index.  Returns (final_triple, total_steps, number_of_batches).

    While index i (value m) stays the leftmost minimum, each step
    subtracts m from the other two entries.  The batch length is the
    largest k >= 1 such that the first k-1 steps keep i chosen and
    the k-th step is still a legal Euc3 step (entries positive before
    it); after the batch either an entry is zero or the chosen index
    changes.  Equivalence with euc3 is verified on censuses in tests.
    """
    v = list(_check(v))
    steps = 0
    batches = 0
    while all(x > 0 for x in v):
        i = argmin_index(v, "left")
        m = v[i]
        # Step t (0-based) of the batch has i chosen iff every other
        # entry v[j]-t*m does not beat i: > m for j < i (ties go
        # left), >= m for j > i.  Counting such t per coordinate:
        # j < i allows floor((v[j]-1)/m) steps, j > i allows
        # floor(v[j]/m) steps; the batch is the minimum.  A zero
        # created by the last batch step can only sit at j > i, and
        # then the count from that coordinate stops exactly there.
        k = min(
            (v[j] - 1) // m if j < i else v[j] // m
            for j in range(3)
            if j != i
        )
        for j in range(3):
            if j != i:
                v[j] -= k * m
        steps += k
        batches += 1
    return tuple(v), steps, batches


def predecessors(v):
    """All positive triples w with one Euc3 step w -> v.

    Reverse step at index i adds v[i] to the other two entries.  It is
    legal iff the result is positive and i really was the leftmost
    minimum of w: for j < i need w[j] > w[i], i.e. v[j] > 0; for
    j > i need w[j] >= w[i], i.e. v[j] >= 0 (automatic here).
    """
    out = []
    for i in range(3):
        if any(v[j] <= 0 for j in range(i)):
            continue
        w = list(v)
        for j in range(3):
            if j != i:
                w[j] += v[i]
        if all(x > 0 for x in w):
            out.append(tuple(w))
    return out


def reverse_levels(h=1, depth=10):
    """Levels of the predecessor tree of (h, 0, 0); level d holds the
    triples v with P_Euc3(v, h) and exactly d steps."""
    level = {(h, 0, 0)}
    levels = [level]
    for _ in range(depth):
        nxt = set()
        for v in level:
            nxt.update(predecessors(v))
        levels.append(nxt)
        level = nxt
    return levels


def p_triples_upto(M, h=1):
    """All v with max(v) <= M and P_Euc3(v, h), by reverse search.
    Reverse steps never decrease the maximum entry, so pruning at M
    is safe."""
    found = set()
    frontier = {(h, 0, 0)}
    while frontier:
        nxt = set()
        for v in frontier:
            for w in predecessors(v):
                if max(w) <= M and w not in found:
                    found.add(w)
                    nxt.add(w)
        frontier = nxt
    return found


def tribonacci(n):
    """T_0=0, T_1=0, T_2=1, T_{k}=T_{k-1}+T_{k-2}+T_{k-3}."""
    if n < 3:
        return (0, 0, 1)[n]
    a, b, c = 0, 0, 1
    for _ in range(n - 2):
        a, b, c = b, c, a + b + c
    return c


def census(M, tie="left"):
    """Full census of triples in [1, M]^3."""
    zero = Counter()
    p_count = 0
    p_primitive = 0
    steps_total = 0
    max_steps = -1
    max_triples = []
    final_ratio = Counter()  # sorted nonzero finals divided by gcd
    first_eq_gcd = 0
    steps_hist = Counter()
    for a in range(1, M + 1):
        for b in range(1, M + 1):
            for c in range(1, M + 1):
                final, steps, _ = euc3((a, b, c), tie)
                zero[zero_pattern(final)] += 1
                steps_total += steps
                steps_hist[steps] += 1
                if steps > max_steps:
                    max_steps, max_triples = steps, [(a, b, c)]
                elif steps == max_steps:
                    max_triples.append((a, b, c))
                if final[1] == 0 and final[2] == 0:
                    p_count += 1
                    if final[0] == 1:
                        p_primitive += 1
                g = gcd(gcd(a, b), c)
                if final[0] == g:
                    first_eq_gcd += 1
                nz = tuple(sorted(x // g for x in final if x > 0))
                final_ratio[nz] += 1
    total = M ** 3
    return {
        "M": M,
        "total": total,
        "zero_patterns": dict(zero),
        "p_count": p_count,
        "p_primitive": p_primitive,
        "p_rate": Fraction(p_count, total),
        "avg_steps": Fraction(steps_total, total),
        "max_steps": max_steps,
        "max_triples": max_triples,
        "first_eq_gcd": first_eq_gcd,
        "final_ratio": final_ratio,
        "steps_hist": steps_hist,
    }


def permutation_report(M):
    """How much does coordinate order matter?  Distinct-entry triples
    in [1, M]^3, all 6 permutations each."""
    total = 0
    order_matters = 0
    p_by_rank = Counter()
    for a in range(1, M + 1):
        for b in range(1, M + 1):
            for c in range(1, M + 1):
                if len({a, b, c}) < 3:
                    continue
                total += 1
                outcomes = set()
                for perm in permutations((a, b, c)):
                    final, steps, _ = euc3(perm)
                    outcomes.add((final, steps))
                    if final[1] == 0 and final[2] == 0:
                        rank = tuple(sorted(range(3), key=lambda i: perm[i]))
                        p_by_rank[rank] += 1
                if len(outcomes) > 1:
                    order_matters += 1
    return {"total": total, "order_matters": order_matters,
            "p_by_rank": dict(p_by_rank)}


def variant(v, mode):
    """Ablations.  Returns (final, steps) or (None, steps) if the
    variant does not stop within a generous cap.

    modes:
      'one'   subtract the minimum from only the next entry cyclically
      'max'   subtract the maximum entry from the other two
              (entries may go negative; stop when an entry is <= 0)
      'all'   subtract the minimum from all three entries
      'right' Euc3 with rightmost tie-breaking
    """
    v = list(_check(v))
    steps = 0
    while all(x > 0 for x in v):
        if steps > 100000:
            return None, steps
        if mode == "right":
            v, _ = step(tuple(v), "right")
            v = list(v)
        elif mode == "one":
            i = argmin_index(v, "left")
            v[(i + 1) % 3] -= v[i]
        elif mode == "max":
            i = max(range(3), key=lambda j: (v[j], -j))
            for j in range(3):
                if j != i:
                    v[j] -= v[i]
        elif mode == "all":
            m = min(v)
            v = [x - m for x in v]
        else:
            raise ValueError(mode)
        steps += 1
    return tuple(v), steps


def variant_census(M, mode):
    zero = Counter()
    p_like = 0
    steps_total = 0
    stopped = 0
    for a in range(1, M + 1):
        for b in range(1, M + 1):
            for c in range(1, M + 1):
                final, steps = variant((a, b, c), mode)
                if final is None:
                    continue
                stopped += 1
                steps_total += steps
                zero[zero_pattern(final)] += 1
                if final[1] == 0 and final[2] == 0 and final[0] > 0:
                    p_like += 1
    return {"M": M, "mode": mode, "stopped": stopped,
            "zero_patterns": dict(zero), "p_like": p_like,
            "avg_steps": Fraction(steps_total, stopped) if stopped else None}
