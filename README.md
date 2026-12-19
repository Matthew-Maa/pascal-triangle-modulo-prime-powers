# Pascal's triangle modulo prime powers

Take Pascal's triangle and blacken the entries that are not divisible by M. For M = 2 this is Sierpiński's triangle. I wanted to know what happens for other M, and this repository has the write-up, the code and the pictures.

For a prime p the limiting picture has dimension log_p(p(p+1)/2). For a composite M, Reiter (1993) conjectured that only the largest prime factor P of M matters: the dimension should be log_P(P(P+1)/2). This write-up proves that conjecture, and then describes the shapes more closely.

## Counting

Let A_M(N) be the number of pairs (a,b) with a + b < N such that M does not divide C(a+b,a). This is the number of black entries among the first N rows.

Kummer's theorem says that the exponent of p in C(a+b,a) is the number of carries when a and b are added in base p. For a prime p there are no carries to count: in each digit a and b can be anything with a_i + b_i < p, which gives p(p+1)/2 choices, so A_p(p^k) = T^k with T = p(p+1)/2. For a prime power p^e one counts strings of carries. For a general M = ∏ p_i^{e_i}, the entry is black exactly when it is black for some p_i^{e_i}; hence

    max_i A_{p_i^{e_i}}(N) ≤ A_M(N) ≤ sum_i A_{p_i^{e_i}}(N).

After taking logs and dividing by log N, both ends tend to log_{p_i}(p_i(p_i+1)/2) with p_i the largest prime factor P, because x ↦ log_x(x(x+1)/2) increases with x. So the limit is log_P(P(P+1)/2): Reiter's conjecture.

## The shapes

Fix q = p^e. Rescaling the black lattice points by powers of p and taking the closure gives a compact set Λ_q. For t > 0 put Φ_q(t) = t^{-1}(Λ_q ∩ {u+v ≤ t}). Then Φ_q(pt) = Φ_q(t), so t is a parameter on a circle.

The map t ↦ Φ_q(t) is injective. For 1 ≤ s < t ≤ p its sharp Lipschitz constants in the Euclidean, supremum and ℓ¹ Hausdorff norms are √2, 1 and 2. In the circular metric, c_q = inf d_H(Φ_q(t), Φ_q(t')) / ρ(t,t') is of order p^{-e}. A slice at t = u/p^k is an explicit union of intervals. For t not in Z[1/p] the slice is uncountable, nowhere dense and has measure zero, with an explicit Hausdorff dimension. The curve has length √2 log p. There are also results on the carry spectrum, multinomial coefficients, and an exact formula for A_p(N) for every N.

## A question about the beauty of Pascal's triangle

Which of these pictures do people find beautiful? In December 2026 I ran a small anonymous questionnaire with eight of them: m = 2, 4, 8, 16, 32 at N = 256 and m = 3, 9, 27 at N = 243, shown under blind labels in a shuffled order.

31 answers came back. The rules were fixed in advance (incomplete, under 20 seconds, or a repeated IP), which left 24 valid ones. The mean ranking puts m = 8 first (3.42) and m = 3 last (5.54); Friedman chi-square = 16.5, p = 0.02, Kendall W = 0.10. The rankings disagree with one another: the SD of a person's rho between rank and ink density is 0.71; 10 of 24 prefer denser pictures, 7 prefer sparser, 7 are in between. For the ink-matched pair (m = 8 against m = 9), 13 of 24 chose m = 8, exact 95% interval [0.33, 0.74] — inconclusive. With 24 answers below the planned 40, everything is exploratory.

The de-identified data, the charts, the two scripts that recompute every number, and the Chinese report (5 pages) are in `aesthetics/`.

## Files

- `paper/en/` — English write-up (26 pages) and LaTeX source.
- `paper/zh/` — Chinese version (30 pages) and LaTeX source.
- `code/` — Python checks: `kummer.py`, `counting.py`, `slices.py`, `shapes.py`, and `verify_all.py` to run them.
- `figures/` — three pictures drawn by `code/shapes.py`.
- `aesthetics/` — the questionnaire: data, charts, scripts, and the 5-page Chinese report.
- `timestamp/` — SHA-256 manifest and timestamps.

## Running the checks

    pip install -r requirements.txt
    python code/verify_all.py
    python code/shapes.py

`verify_all.py` checks Kummer's theorem for p = 2, 3, 5, 7 and 0 ≤ a, b < 40; A_p(p^k) = T^k and the exact formula for A_p(N) for N < 130; and the carry-string formula for A_{p^e}(p^k) on small cases. `slices.py` builds the interval union for a rational t: t = 13/8, p = 2, e = 2 gives six intervals. `shapes.py` redraws the figures. The programs check finitely many cases; the proofs are in the write-up.
