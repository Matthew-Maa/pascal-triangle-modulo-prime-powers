#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Questionnaire analysis for the aesthetic study (`aesthetics/`).

Reads the de-identified data in `aesthetics/data/` and writes:
  data/figure_stats.csv   per-picture summary
  data/tests.json         all test statistics quoted in the report
  data/batch_compare.csv  mean ranks by batch
  figures/*.png           four charts

Run from the repository root:

    python aesthetics/analysis.py

Requires: numpy, scipy, matplotlib.  The simulation seeds are fixed, so the
bootstrap intervals reproduce exactly.
"""
import os
import json
import numpy as np
import pandas as pd
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
FIGS = os.path.join(HERE, 'figures')
os.makedirs(FIGS, exist_ok=True)

MS = [2, 3, 4, 8, 9, 16, 27, 32]
SEED = 20261219

stim = pd.read_csv(os.path.join(DATA, 'stimuli.csv'))
stim = stim.set_index('m').loc[MS].reset_index()
allresp = pd.read_csv(os.path.join(DATA, 'responses.csv'))
excl = allresp[allresp['kept'] == 0]
resp = allresp[allresp['kept'] == 1].reset_index(drop=True)
R = resp[['rank_m%d' % m for m in MS]].to_numpy(float)
n = len(resp)
assert n == 24 and (R.sum(1) == 36).all()

dens = stim['density'].to_numpy(float)
base = stim['base'].to_numpy(int)
mval = stim['m'].to_numpy(int)
mr = R.mean(0)
med = np.median(R, 0)
sd = R.std(0, ddof=1)
se = sd / np.sqrt(n)

# ---------- per-figure stats ----------
rows = []
for j, m in enumerate(mval):
    counts = np.bincount(R[:, j].astype(int), minlength=9)[1:]
    rows.append(dict(m=int(m), base=int(base[j]), N=int(stim['N'][j]), density=float(dens[j]),
                     dimension=float(stim['dimension'][j]), mean_rank=round(float(mr[j]), 3),
                     median_rank=float(med[j]), sd_rank=round(float(sd[j]), 3),
                     se_rank=round(float(se[j]), 3),
                     n_first=int(counts[0]), n_last=int(counts[7]),
                     **{'count_rank_%d' % k: int(counts[k - 1]) for k in range(1, 9)}))
fs = pd.DataFrame(rows).sort_values('mean_rank')
fs.to_csv(os.path.join(DATA, 'figure_stats.csv'), index=False)

# ---------- overall test ----------
chi2, p_fried = stats.friedmanchisquare(*[R[:, j] for j in range(8)])
W = chi2 / (n * 7)

# ---------- post-hoc: exact sign-flip permutation over respondents, Holm ----------
def signflip_p(d, n_perm=20000, seed=0):
    rng = np.random.default_rng(seed)
    obs = abs(d.mean())
    signs = rng.choice([-1, 1], size=(n_perm, len(d)))
    perm = (signs * d).mean(1)
    return float((np.sum(np.abs(perm) >= obs - 1e-12) + 1) / (n_perm + 1))

pairs = []
for a in range(8):
    for b in range(a + 1, 8):
        d = R[:, a] - R[:, b]
        pairs.append(dict(a=int(mval[a]), b=int(mval[b]), diff=round(float(d.mean()), 3),
                          p_raw=signflip_p(d, seed=1000 + 10 * a + b)))
ps = np.array([x['p_raw'] for x in pairs])
order = np.argsort(ps)
adj = np.empty(len(ps))
run = 0.0
for rank_, idx in enumerate(order):
    run = max(run, min(1.0, (len(ps) - rank_) * ps[idx]))
    adj[idx] = run
for i, x in enumerate(pairs):
    x['p_holm'] = round(float(adj[i]), 4)
pairs_sorted = sorted(pairs, key=lambda x: x['p_raw'])

# ---------- individual rho vs density ----------
rho = resp['rho_density'].to_numpy(float)
# recompute to be safe
rho2 = np.array([stats.spearmanr(R[i], dens)[0] for i in range(n)])
assert np.allclose(rho, rho2, atol=1e-3)
D = float(rho.std(ddof=1))
D_THR = 0.43   # pre-registered threshold at n = 24 (D-threshold table)

# ---------- matched pair m=8 vs m=9 ----------
i8, i9 = mval.tolist().index(8), mval.tolist().index(9)
ahead8 = int((R[:, i8] < R[:, i9]).sum())
tie = int((R[:, i8] == R[:, i9]).sum())
from scipy.stats import beta
lo = 0.0 if ahead8 == 0 else beta.ppf(0.025, ahead8, n - ahead8 + 1)
hi = 1.0 if ahead8 == n else beta.ppf(0.975, ahead8 + 1, n - ahead8)

# ---------- quadratic on the base-2 sequence ----------
j2 = [j for j in range(8) if base[j] == 2]
j2 = sorted(j2, key=lambda j: dens[j])
x2 = dens[j2]
y2 = mr[j2]
co = np.polyfit(x2, y2, 2)
vertex = float(-co[1] / (2 * co[0]))
rng = np.random.default_rng(SEED)
boot = []
for _ in range(10000):
    idx = rng.integers(0, n, n)
    mb = R[idx][:, j2].mean(0)
    cb = np.polyfit(x2, mb, 2)
    if cb[0] > 1e-9:
        boot.append(-cb[1] / (2 * cb[0]))
boot = np.array(boot)

def r2(y, yh):
    return float(1 - ((y - yh) ** 2).sum() / ((y - y.mean()) ** 2).sum())

# ---------- how much does the mean ranking represent a person ----------
rho_mean = np.array([stats.spearmanr(R[i], mr)[0] for i in range(n)])
rng = np.random.default_rng(7)
sh = []
for _ in range(2000):
    perm = rng.permutation(n)
    h1, h2 = perm[:n // 2], perm[n // 2:]
    sh.append(stats.spearmanr(R[h1].mean(0), R[h2].mean(0))[0])
pw = [stats.spearmanr(R[i], R[j])[0] for i in range(n) for j in range(i + 1, n)]

# ---------- batches ----------
batch = resp['batch'].to_numpy()
bt = {}
for b in ['A', 'B', 'C']:
    sel = batch == b
    if sel.any():
        bt[b] = dict(n=int(sel.sum()), mean_rank=[round(float(x), 3) for x in R[sel].mean(0)])
sp_ab = float(stats.spearmanr(R[batch == 'A'].mean(0), R[batch == 'B'].mean(0))[0])
pd.DataFrame([dict(batch=b, n=bt[b]['n'], **{'mean_rank_m%d' % m: bt[b]['mean_rank'][k] for k, m in enumerate(MS)})
              for b in bt]).to_csv(os.path.join(DATA, 'batch_compare.csv'), index=False)

# ---------- sensitivity: all complete rankings (ignore time / IP rules) ----------
fa = allresp[allresp['n_ranked'] == 8]
Rf = fa[['rank_m%d' % m for m in MS]].to_numpy(float)
sens = dict(n=int(len(fa)),
            mean_rank=[round(float(x), 3) for x in Rf.mean(0)],
            spearman_vs_main=round(float(stats.spearmanr(Rf.mean(0), mr)[0]), 3),
            top3=[int(mval[k]) for k in np.argsort(Rf.mean(0))[:3]])

# ---------- write tests.json ----------
tests = {
    'n_raw': int(n + len(excl)), 'n_valid': int(n), 'n_excluded': int(len(excl)),
    'friedman': dict(chi2=round(float(chi2), 3), df=7, p=round(float(p_fried), 4),
                     kendall_W=round(float(W), 4)),
    'mean_rank': {str(int(m)): round(float(mr[j]), 3) for j, m in enumerate(mval)},
    'spearman_meanrank_density_8points': round(float(stats.spearmanr(mr, dens)[0]), 3),
    'posthoc_signflip_holm': pairs_sorted,
    'individual_rho': dict(mean=round(float(rho.mean()), 3), sd=round(float(rho.std(ddof=1)), 3),
                           median=round(float(np.median(rho)), 3),
                           min=round(float(rho.min()), 3), max=round(float(rho.max()), 3),
                           n_denser=int((rho <= -0.5).sum()), n_sparser=int((rho >= 0.5).sum()),
                           n_none=int((np.abs(rho) < 0.5).sum())),
    'D': dict(value=round(D, 3), threshold_n24=D_THR,
              threshold_source='pre-registered D threshold table, n = 24'),
    'matched_pair_8_vs_9': dict(m8_ahead=int(ahead8), ties=int(tie), n=int(n),
                                prop=round(ahead8 / n, 3), ci95=[round(float(lo), 3), round(float(hi), 3)]),
    'quadratic_base2': dict(x=[round(float(v), 4) for v in x2], y=[round(float(v), 3) for v in y2],
                            coeffs=[round(float(c), 4) for c in co], vertex=round(vertex, 4),
                            vertex_ci95=[round(float(np.percentile(boot, 2.5)), 3),
                                         round(float(np.percentile(boot, 97.5)), 3)],
                            p_vertex_in_predicted_range=round(float(((boot >= 0.35) & (boot <= 0.55)).mean()), 3),
                            r2_quadratic=round(r2(y2, np.polyval(co, x2)), 3),
                            r2_linear=round(r2(y2, np.polyval(np.polyfit(x2, y2, 1), x2)), 3),
                            n_boot=int(len(boot))),
    'aggregation': dict(person_vs_meanrank_rho_median=round(float(np.median(rho_mean)), 3),
                        person_vs_meanrank_iqr=[round(float(np.percentile(rho_mean, 25)), 3),
                                                round(float(np.percentile(rho_mean, 75)), 3)],
                        n_ge_0_7=int((rho_mean >= 0.7).sum()), n_le_0=int((rho_mean <= 0).sum()),
                        split_half_spearman_median=round(float(np.median(sh)), 3),
                        split_half_10_90=[round(float(np.percentile(sh, 10)), 3),
                                          round(float(np.percentile(sh, 90)), 3)],
                        pairwise_respondent_spearman_median=round(float(np.median(pw)), 3)),
    'batches': dict(**bt, spearman_A_B=round(sp_ab, 3)),
    'sensitivity_all_complete': sens,
}
with open(os.path.join(DATA, 'tests.json'), 'w', encoding='utf-8') as f:
    json.dump(tests, f, ensure_ascii=False, indent=1)

# ---------- figures ----------
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

INK = '#1f3a5f'
ORANGE = '#d9662c'
GREY = '#8a8578'
CREAM = '#faf7ee'
plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False,
                     'figure.facecolor': CREAM, 'axes.facecolor': CREAM,
                     'savefig.facecolor': CREAM, 'axes.edgecolor': '#5a5446',
                     'text.color': '#26221a', 'axes.labelcolor': '#26221a',
                     'xtick.color': '#26221a', 'ytick.color': '#26221a'})

# --- fig_mean_rank.png
fig, ax = plt.subplots(1, 2, figsize=(10.6, 4.2), dpi=160,
                       gridspec_kw={'width_ratios': [1.25, 1]})
OFF = {2: (6, 8, 'left'), 3: (6, -18, 'left'), 4: (6, -18, 'left'), 8: (6, -18, 'left'),
       9: (6, -18, 'left'), 16: (6, 8, 'left'), 27: (6, -18, 'left'), 32: (6, -18, 'left')}
for b, col, mk, ls, lab, mfc in [(2, INK, 'o', '-', 'base 2 (N = 256)', INK),
                                 (3, ORANGE, 's', '--', 'base 3 (N = 243)', CREAM)]:
    sel = base == b
    xs = dens[sel]; ys = mr[sel]; es = se[sel]; ms = mval[sel]
    ax[0].errorbar(xs, ys, yerr=es, fmt=mk + ls, color=col, ms=7, lw=1.4, capsize=3,
                   mfc=mfc, label=lab)
    for x_, y_, m_ in zip(xs, ys, ms):
        dx, dy, ha = OFF[int(m_)]
        ax[0].annotate('m=%d' % m_, (x_, y_), textcoords='offset points', xytext=(dx, dy),
                       ha=ha, fontsize=8, color=col)
xx = np.linspace(0.16, 0.86, 120)
ax[0].plot(xx, np.polyval(co, xx), ':', color=INK, lw=1.0, alpha=0.85)
ax[0].set_xlabel('ink density (fraction of black cells)')
ax[0].set_ylabel('mean rank (1 = most beautiful)')
ax[0].invert_yaxis()
ax[0].set_xlim(0.15, 0.90)
ax[0].set_title('A. Mean rank vs. ink density (n = 24)', loc='left', fontsize=10)
ax[0].legend(frameon=False, fontsize=8, loc='lower right')
ax[0].grid(alpha=0.25, lw=0.5)

o = np.argsort(mr)
lab = ['m=%d' % mval[k] for k in o]
colr = [INK if base[k] == 2 else ORANGE for k in o]
ax[1].barh(range(8), mr[o], xerr=se[o], color=colr, height=0.62, capsize=3)
ax[1].set_yticks(range(8)); ax[1].set_yticklabels(lab, fontsize=8)
ax[1].invert_yaxis()
ax[1].set_xlabel('mean rank (1 = most beautiful)')
ax[1].set_xlim(0, 7)
ax[1].set_title('B. Per-figure mean rank', loc='left', fontsize=10)
ax[1].grid(axis='x', alpha=0.25, lw=0.5)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, 'fig_mean_rank.png'), bbox_inches='tight')
plt.close(fig)

# --- fig_individual_rho.png
o = np.argsort(rho)
cols = [INK if rho[k] <= -0.5 else (ORANGE if rho[k] >= 0.5 else GREY) for k in o]
fig, ax = plt.subplots(figsize=(7.6, 3.5), dpi=160)
ax.bar(range(n), rho[o], color=cols, width=0.72)
ax.axhline(0.5, color=GREY, lw=0.8, ls=':')
ax.axhline(-0.5, color=GREY, lw=0.8, ls=':')
ax.axhline(0, color='#5a5446', lw=0.8)
ax.set_ylim(-1.12, 1.12)
ax.set_xlabel('respondent (sorted by rho)')
ax.set_ylabel('Spearman rho (rank vs. ink density)')
ax.set_title('Each respondent\'s preference for density (n = 24);  D = %.2f' % D, loc='left', fontsize=10)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=INK, label='denser preferred (rho <= -0.5): %d' % (rho <= -0.5).sum()),
                   Patch(color=ORANGE, label='sparser preferred (rho >= 0.5): %d' % (rho >= 0.5).sum()),
                   Patch(color=GREY, label='no clear direction: %d' % (np.abs(rho) < 0.5).sum())],
          frameon=False, fontsize=7.5, loc='lower right')
ax.grid(axis='y', alpha=0.25, lw=0.5)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, 'fig_individual_rho.png'), bbox_inches='tight')
plt.close(fig)

# --- fig_rank_distribution.png (heatmap, rows sorted by mean rank) ---
cnt = np.zeros((8, 8), int)
for j in range(8):
    cnt[j] = np.bincount(R[:, j].astype(int), minlength=9)[1:]
ordr = np.argsort(mr)
M = cnt[ordr]
fig, ax = plt.subplots(figsize=(6.6, 4.1), dpi=160)
im = ax.imshow(M, cmap='Blues', aspect='auto', vmin=0, vmax=M.max())
for i in range(8):
    for j in range(8):
        v = M[i, j]
        if v:
            ax.text(j, i, str(v), ha='center', va='center', fontsize=8.5,
                    color='white' if v >= 6 else '#26221a')
ax.set_yticks(range(8)); ax.set_yticklabels(['m=%d' % mval[k] for k in ordr], fontsize=8.5)
ax.set_xticks(range(8)); ax.set_xticklabels(['#%d' % (k + 1) for k in range(8)], fontsize=8.5)
ax.set_xlabel('rank given (1 = most beautiful)')
ax.set_title('Rank distribution (counts, n = 24), rows ordered by mean rank', loc='left', fontsize=10)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, 'fig_rank_distribution.png'), bbox_inches='tight')
plt.close(fig)

# --- fig_batch.png ---
fig, ax = plt.subplots(figsize=(4.8, 4.2), dpi=160)
ma = R[batch == 'A'].mean(0)
mb = R[batch == 'B'].mean(0)
ax.scatter(ma, mb, s=46, color=INK, zorder=3)
BOFF = {16: (6, 3, 'left'), 32: (-6, -8, 'right')}
for k in range(8):
    dx, dy, ha = BOFF.get(int(mval[k]), (6, 3, 'left'))
    ax.annotate('m=%d' % mval[k], (ma[k], mb[k]), textcoords='offset points', xytext=(dx, dy),
                ha=ha, fontsize=8)
ax.plot([3, 6.2], [3, 6.2], color=GREY, lw=0.8, ls=':')
ax.set_xlabel('mean rank, batch A (n = 12)')
ax.set_ylabel('mean rank, batch B (n = 11)')
ax.set_title('Mean rank in two batches (Spearman %.2f)' % sp_ab, loc='left', fontsize=10)
ax.grid(alpha=0.25, lw=0.5)
fig.tight_layout()
fig.savefig(os.path.join(FIGS, 'fig_batch.png'), bbox_inches='tight')
plt.close(fig)

print('n =', n, ' Friedman chi2 = %.2f p = %.4f W = %.3f' % (chi2, p_fried, W))
print('D = %.3f   mean rho = %.3f' % (D, rho.mean()))
print('mean rank:', dict(zip(mval.tolist(), np.round(mr, 2).tolist())))
print('wrote', os.path.join(DATA, 'figure_stats.csv'), 'and tests.json')
