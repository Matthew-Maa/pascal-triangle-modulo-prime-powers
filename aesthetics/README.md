# Mathematical beauty: a small experiment

Can a simple number computed from a picture predict which picture someone finds more beautiful? I tried this with eight pictures of Pascal's triangle.

The pictures are complete blocks: m = 2, 4, 8, 16, 32 with N = 256 for base 2, and m = 3, 9, 27 with N = 243 for base 3. Their dimension and their ink density are known exactly. In the questionnaire the pictures had blind labels and a shuffled order, and the rules were written down before any data came in.

One person ranked the eight pictures four times. The ranking was very stable: Spearman ρ = 0.81, 0.90, 0.95 between rounds. Three structural indicators did not predict it (ρ = −0.14, −0.12). A prediction made from the average of the first two rounds reached ρ = 0.976 against the third, but that is only remembering this person's taste, not understanding beauty. One multiscale indicator reached ρ = −0.905 and looked like a success. It was not: self-similarity holds at powers of the base, and using powers of 2 for every modulus gave the wrong sign. With the right ruler, ρ = +0.643, and I withdrew the claim.

The questionnaire got 18 answers. The rules fixed in advance removed 6, leaving n = 12. That is too few to test anything, so I only report descriptive numbers. The mean ranking puts m = 8 first, but the order changes when one exclusion rule is changed. For the ink-matched pair (base 2 against base 3), 9 of 12 chose base 2, with exact 95% interval [0.43, 0.95]; that is inconclusive. A two-class Plackett–Luce fit (ΔBIC = −29.8) hints that the average hides two opposite tastes: seven people prefer denser pictures, five prefer sparser ones. This is a guess for a second batch, not a result.

What I take from it: a picture at N = 256 is cut off in the middle of a period unless m divides N. An indicator that ignores this reads the cut as a property of the pattern. Other practical lessons: fix the rules first, prepare 1.5 times the sample size you need, show each person's line, include the ink-density-only baseline, and equalise ink before claiming structure.

The full report is in Chinese: `aesthetics.pdf` (5 pages). The LaTeX source and the figure are here too.
