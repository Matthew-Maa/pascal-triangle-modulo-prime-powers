"""Pictures of the shape family.

Phi_q(t) = t^{-1} (Lambda_q cap {u+v <= t}),   q = p^e.

The finite approximations below use the points (a/q^m, b/q^m) with
a + b <= t q^m and v_p(C(a+b, a)) < e.  They are illustrative only.
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from kummer import carries


def phi_points(p, e, t, m):
    q = p ** e
    Q = q ** m
    top = int(t * Q)
    xs, ys = [], []
    for a in range(top + 1):
        for b in range(top + 1 - a):
            if carries(a, b, p) < e:
                xs.append(a / Q / t)
                ys.append(b / Q / t)
    return np.array(xs), np.array(ys)


def draw(p, e, t, m, out):
    x, y = phi_points(p, e, t, m)
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.scatter(x, y, s=0.15, c="black", linewidths=0)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_aspect("equal")
    ax.set_xlabel(r"$u$")
    ax.set_ylabel(r"$v$")
    ax.set_title(r"$\Phi_{%d^{%d}}(%s)$" % (p, e, t))
    fig.savefig(out, dpi=170, bbox_inches="tight")
    plt.close(fig)
    print(out, len(x), "points")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    figdir = os.path.join(os.path.dirname(here), "figures")
    os.makedirs(figdir, exist_ok=True)
    draw(2, 1, 1.0, 7, os.path.join(figdir, "phi_p2_e1_t1.png"))
    draw(2, 1, 1.6, 7, os.path.join(figdir, "phi_p2_e1_t1p6.png"))
    draw(2, 2, 1.6, 4, os.path.join(figdir, "phi_p2_e2_t1p6.png"))
