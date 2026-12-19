"""Counting entries not divisible by a prime power.

A_M(N) = # {(a,b): a+b < N, M does not divide C(a+b,a)}.

Checked here:
  (1) A_p(p^k) = T^k with T = p(p+1)/2;
  (2) the exact count A_p(N) for arbitrary N (Theorem in Section 4);
  (3) the exact count A_{p^e}(p^k) in terms of runs of carries (Proposition in Section 3).
"""

from math import comb
from kummer import carries, vp


def T(p):
    return p * (p + 1) // 2


def U(p):
    return p * (p - 1) // 2


def A_brute(p, e, N):
    """A_{p^e}(N), by definition (for small N)."""
    total = 0
    for n in range(N):
        for a in range(n + 1):
            if carries(a, n - a, p) < e:
                total += 1
    return total


def A_p_formula(p, N):
    """A_p(N) from the exact formula of Section 4."""
    if N <= 0:
        return 0
    ds = []
    n = N
    while n:
        ds.append(n % p)
        n //= p
    ans = 0
    for i, di in enumerate(ds):
        if di:
            term = di * (di + 1) // 2 * T(p) ** i
            for j in range(i + 1, len(ds)):
                term *= ds[j] + 1
            ans += term
    return ans


def A_e_pk_formula(p, e, k):
    """A_{p^e}(p^k) from the run-of-carries formula of Section 3."""
    t, u = T(p), U(p)
    ans = t ** k
    for j in range(1, e):
        for r in range(1, j + 1):
            if k - j < r:
                continue
            ans += comb(j - 1, r - 1) * comb(k - j, r) * u ** (2 * r) * t ** (k - 2 * r)
    return ans


def check():
    # (1) A_p(p^k) = T^k
    for p in (2, 3, 5):
        for k in range(0, 4):
            assert A_brute(p, 1, p ** k) == T(p) ** k

    # (2) exact formula for A_p(N)
    for p in (2, 3, 5, 7):
        for N in range(1, 130):
            assert A_brute(p, 1, N) == A_p_formula(p, N)

    # (3) exact formula for A_{p^e}(p^k)
    for p in (2, 3, 5):
        for e in (1, 2, 3):
            for k in (1, 2, 3, 4):
                if p ** k <= 700:
                    assert A_brute(p, e, p ** k) == A_e_pk_formula(p, e, k)
    return True


def demo():
    p = 2
    print("A_2(4) =", A_brute(2, 1, 4), " (modulus 2; brute)")
    print("A_4(4) =", A_brute(2, 2, 4), " = 3^2 + 1 = 10")
    print("A_4(2^k) = 3^k (1 + (k-1)/9):",
          [A_e_pk_formula(2, 2, k) for k in range(1, 7)])
    print("A_2(N) at N = 13 (1101_2):", A_p_formula(2, 13), " (formula) =", A_brute(2, 1, 13))


if __name__ == "__main__":
    assert check()
    print("counting checks: all agree.")
    demo()
