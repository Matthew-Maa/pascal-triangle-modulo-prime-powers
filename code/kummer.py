"""Kummer's theorem and base-p carries.

For a prime p and integers a, b >= 0, the exponent of p in C(a+b, a)
equals the number of carries in the base-p addition of a and b.
"""

from math import comb


def digits(n, p):
    """Base-p digits of n, least significant first."""
    if n == 0:
        return [0]
    d = []
    while n:
        d.append(n % p)
        n //= p
    return d


def carries(a, b, p):
    """Number of carries in the base-p addition of a and b."""
    count = 0
    carry = 0
    while a or b or carry:
        s = a % p + b % p + carry
        carry = s // p
        count += carry
        a //= p
        b //= p
    return count


def vp(n, p):
    """Exponent of the prime p in n (n >= 1)."""
    e = 0
    while n % p == 0:
        n //= p
        e += 1
    return e


def check(limit=40):
    for p in (2, 3, 5, 7):
        for a in range(limit):
            for b in range(limit):
                assert vp(comb(a + b, a), p) == carries(a, b, p)
    return True


def demo():
    p = 2
    print("p = 2:  a   b   binary sum   carries   v_2(C(a+b,a))")
    for a, b in ((1, 1), (2, 2), (3, 5), (6, 6)):
        print("%7d %3d   %-10s %6d %12d" % (a, b, bin(a + b)[2:], carries(a, b, p), vp(comb(a + b, a), p)))


if __name__ == "__main__":
    assert check(40)
    print("Kummer check: all pairs with 0 <= a, b < 40, p in {2,3,5,7} agree.")
    demo()
