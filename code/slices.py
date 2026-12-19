"""Rational slices of Lambda_q.

For t = u / p^k with p not dividing u and any e >= 1,

    S(t) = { x : (x, t-x) in Lambda_{p^e} }
         = union of [j/p^k, (j+1)/p^k] over 0 <= j <= u-1 with v_p(C(u-1,j)) < e.

This file builds those intervals exactly (rational arithmetic) for given data.
"""

from fractions import Fraction
from math import comb
from kummer import vp


def slice_indices(p, e, u):
    """The indices j in {0, ..., u-1} with v_p(C(u-1,j)) < e."""
    return [j for j in range(u) if vp(comb(u - 1, j), p) < e]


def slice_intervals(p, e, u, k):
    """The intervals of S(u/p^k), as pairs of Fractions."""
    q = p ** k
    return [(Fraction(j, q), Fraction(j + 1, q)) for j in slice_indices(p, e, u)]


def examples():
    cases = [
        (2, 2, 13, 3),   # t = 13/8
        (2, 2, 3, 1),    # t = 3/2
        (2, 1, 1, 0),    # t = 1
    ]
    for p, e, u, k in cases:
        iv = slice_intervals(p, e, u, k)
        total = sum(b - a for a, b in iv)
        print("p=%d e=%d t=%d/%d^%d: %d intervals, total length %s" % (p, e, u, p, k, len(iv), total))
        print("   " + ", ".join("[%s,%s]" % (a, b) for a, b in iv))

    # t = 3/2, p = 2, e = 2: the slice is [0, 3/2].
    assert slice_intervals(2, 2, 3, 1) == [
        (Fraction(0), Fraction(1, 2)), (Fraction(1, 2), Fraction(1)), (Fraction(1), Fraction(3, 2))]

    # t = 13/8, p = 2, e = 2: six intervals (0,1/8), (1/4,3/8), (1/2,5/8),
    # (1,9/8), (5/4,11/8), (3/2,13/8).
    iv = slice_intervals(2, 2, 13, 3)
    assert iv == [(Fraction(0), Fraction(1, 8)), (Fraction(1, 4), Fraction(3, 8)),
                  (Fraction(1, 2), Fraction(5, 8)), (Fraction(1), Fraction(9, 8)),
                  (Fraction(5, 4), Fraction(11, 8)), (Fraction(3, 2), Fraction(13, 8))]

    # At t = 5/4, p = 2, e = 1: v_2(C(4,j)) < 1 only for j = 0, 4,
    # so the slice is [0,1/4] union [1,5/4].
    assert slice_intervals(2, 1, 5, 2) == [(Fraction(0), Fraction(1, 4)), (Fraction(1), Fraction(5, 4))]


if __name__ == "__main__":
    examples()
    print("slice checks: OK")
