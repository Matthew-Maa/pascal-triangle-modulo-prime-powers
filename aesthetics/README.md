# Which Pascal's triangle picture looks best? A questionnaire

Eight pictures of Pascal's triangle modulo m were shown to respondents under blind labels, in a shuffled order. 31 answers were collected in December 2026; the rules fixed in advance removed 7, leaving 24 valid rankings. This folder has the de-identified data, the charts and a 5-page Chinese report (`aesthetics.pdf`).

## The pictures

All are complete blocks, N = p^k: base 2 is m = 2, 4, 8, 16, 32 at N = 256; base 3 is m = 3, 9, 27 at N = 243. Their dimension and their ink density (the fraction of black cells) are known exactly (see `data/stimuli.csv`). The pair m = 8 and m = 9 has the same ink density (0.5245 against 0.5246) and different bases.

## What was found (n = 24, exploratory)

* **Mean rank** (1 = best): m = 8 is first (3.42), m = 4 and m = 9 tie at 3.96, then m = 32 (4.25), m = 16 (4.33), m = 2 (5.25), m = 27 (5.29), m = 3 last (5.54). Friedman chi-square = 16.50, p = 0.021; Kendall W = 0.098. Only one pairwise comparison survives Holm correction: m = 4 above m = 3.
* **Ink density.** The five base-2 pictures go 5.25, 3.96, 3.42, 4.33, 4.25 with density: a U in rank. A quadratic fit has its vertex at 0.556, bootstrap 95% interval [0.377, 0.872]; the linear fit has R2 = 0.15 against 0.78 for the quadratic. Shape only — with 24 answers the vertex cannot be pinned down.
* **Matched pair m = 8 vs m = 9.** 13 of 24 rank m = 8 first, 11 rank m = 9 first; exact 95% interval [0.328, 0.744]. Inconclusive.
* **People disagree.** For each respondent, rho = Spearman(rank, density). Mean -0.08, SD 0.710, range -1.00 to 0.98. 10 respondents have rho <= -0.5 (prefer denser), 7 have rho >= 0.5 (prefer sparser), 7 are in between. D = 0.710 exceeds the pre-fixed threshold 0.43 for n = 24. In an exploratory two-class Plackett-Luce fit, delta BIC = -45.4 for two classes against one: 10 people with mean rho -0.76, 14 with mean rho +0.41. Two classes do not mean there are two kinds of people; this is a lead, not a result.
* **The mean ranking represents nobody well.** A person's rho with the mean ranking has median 0.35 (IQR 0.09-0.59); 1 of 24 reaches 0.7, 6 of 24 are <= 0. Yet the mean ranking is repeatable: a random split into two halves gives median rho 0.60.

Because 24 is below the planned 40, all tests are exploratory. The eight pictures differ in dimension only slightly (1.585 or 1.631), so these data cannot test the inverted-U story about dimension.

## Files

- `aesthetics.pdf` — the Chinese report (5 pages).
- `analysis.py` — reads `data/stimuli.csv` and `data/responses.csv`, writes `data/figure_stats.csv`, `data/tests.json`, `data/batch_compare.csv` and the four charts in `figures/`.
- `mixture.py` — the two-class fit, writes `data/mixture.json`.
- `data/responses.csv` — all 31 answers, de-identified: id, batch, seconds, number ranked, kept, exclusion reason, ranks by m, rho, direction, free-text theme code. No IP addresses, no submission times, no verbatim free text.
- `data/stimuli.csv`, `data/figure_stats.csv`, `data/tests.json`, `data/batch_compare.csv`, `data/mixture.json` — parameters and results.
- `figures/` — `fig_mean_rank.png`, `fig_individual_rho.png`, `fig_rank_distribution.png`, `fig_batch.png`.

Run from the repository root:

    python aesthetics/analysis.py
    python aesthetics/mixture.py

The seeds are fixed, so the bootstrap intervals and permutation p-values reproduce. The raw workbook (which contains IP addresses and submission times) is not published; `responses.csv` is derived from it.
