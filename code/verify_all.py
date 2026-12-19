"""Run all the finite checks of this repository.

    python code/verify_all.py

Exit code 0 if every check passes.
"""

import kummer
import counting
import slices


def main():
    print("[1] Kummer: v_p(C(a+b,a)) equals the number of base-p carries")
    assert kummer.check(40)
    print("    ok, all 0 <= a,b < 40, p in {2,3,5,7}")

    print("[2] Counting: A_p(p^k)=T^k, A_p(N) formula, A_{p^e}(p^k) formula")
    assert counting.check()
    print("    ok")

    print("[3] Rational slices: intervals from the exact formula")
    slices.examples()

    print("ALL PASS")


if __name__ == "__main__":
    main()
