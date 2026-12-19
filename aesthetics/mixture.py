#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exploratory two-class Plackett-Luce mixture fit for the questionnaire data.

Reads aesthetics/data/{stimuli,responses}.csv; writes aesthetics/data/mixture.json.

    python aesthetics/mixture.py
"""
import os
import json
import numpy as np
import pandas as pd
from scipy import optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, 'data')
MS = [2, 3, 4, 8, 9, 16, 27, 32]

stim = pd.read_csv(os.path.join(DATA, 'stimuli.csv')).set_index('m').loc[MS].reset_index()
allr = pd.read_csv(os.path.join(DATA, 'responses.csv'))
resp = allr[allr['kept'] == 1].reset_index(drop=True)
n = len(resp)
dens = stim['density'].to_numpy(float)

# ranks -> order of picture indices (0..7), best first
RK = resp[['rank_m%d' % m for m in MS]].to_numpy(float)
orders = np.argsort(RK, axis=1)


def ll_all(theta):
    ex = np.exp(theta[orders])
    suf = np.cumsum(ex[:, ::-1], axis=1)[:, ::-1]
    return (theta[orders] - np.log(suf)).sum(axis=1)


def fit_weighted(w, restarts=3, seed=0):
    rng = np.random.default_rng(seed)

    def negll(par):
        th = np.append(par, 0.0)
        return -float((w * ll_all(th)).sum())

    best = None
    for s in range(restarts):
        x0 = rng.normal(0, 0.4, 7) if s else np.zeros(7)
        r = optimize.minimize(negll, x0, method='L-BFGS-B', options={'maxiter': 500, 'ftol': 1e-10})
        if best is None or r.fun < best.fun:
            best = r
    return np.append(best.x, 0.0), -best.fun


def em(K, n_init=8, iters=150, seed=4321):
    rng = np.random.default_rng(seed)
    th1, _ = fit_weighted(np.ones(n), 3, 0)
    best = None
    for init in range(n_init):
        theta = np.array([th1 + rng.normal(0, 0.6, 8) for _ in range(K)])
        pi = np.ones(K) / K
        ll_old = -np.inf
        for it in range(iters):
            logp = np.zeros((n, K))
            for k in range(K):
                logp[:, k] = np.log(max(pi[k], 1e-12)) + ll_all(theta[k])
            mx = logp.max(axis=1, keepdims=True)
            p = np.exp(logp - mx)
            p /= p.sum(axis=1, keepdims=True)
            ll = float((mx[:, 0] + np.log(np.exp(logp - mx).sum(axis=1))).sum())
            pi = p.mean(axis=0)
            for k in range(K):
                theta[k], _ = fit_weighted(p[:, k], 1, 0)
            if abs(ll - ll_old) < 1e-7:
                break
            ll_old = ll
        if best is None or ll > best[0]:
            best = (ll, theta.copy(), pi.copy(), p.copy())
    ll, theta, pi, p = best
    pc = K * 7 + (K - 1)
    return dict(ll=ll, bic=-2 * ll + pc * np.log(n), params=pc, pi=pi, theta=theta, resp=p)


th1, ll1 = fit_weighted(np.ones(n), 5, 0)
bic1 = -2 * ll1 + 7 * np.log(n)
out = {'n': n, 'K1': dict(ll=ll1, bic=bic1, theta=th1.tolist()),
       'K2': None, 'K3': None}

rho = resp['rho_density'].to_numpy(float)
for K in (2, 3):
    r = em(K, n_init=8 if K == 2 else 4)
    hard = r['resp'].argmax(1)
    d = dict(ll=r['ll'], bic=r['bic'], params=r['params'], pi=r['pi'].round(4).tolist(),
             theta=r['theta'].round(3).tolist(),
             size=[int((hard == k).sum()) for k in range(K)],
             size_pi_round=[round(float(x), 3) for x in r['pi']],
             rho_mean=[round(float(rho[hard == k].mean()), 3) for k in range(K)],
             members={str(k): [int(x) for x in resp['id'].to_numpy()[hard == k]] for k in range(K)},
             order=[[int(MS[j]) for j in np.argsort(-r['theta'][k])] for k in range(K)],
             posterior_max_mean=round(float(r['resp'].max(1).mean()), 4))
    out['K%d' % K] = d
    print('K=%d ll=%.2f bic=%.2f  sizes=%s rho_mean=%s' % (K, r['ll'], r['bic'], d['size'], d['rho_mean']))
out['dBIC_2_1'] = round(out['K2']['bic'] - out['K1']['bic'], 2)
out['dBIC_3_2'] = round(out['K3']['bic'] - out['K2']['bic'], 2)
print('dBIC(2-1)=%.2f, dBIC(3-2)=%.2f' % (out['dBIC_2_1'], out['dBIC_3_2']))
print('K2 order:', out['K2']['order'])
with open(os.path.join(DATA, 'mixture.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print('wrote', os.path.join(DATA, 'mixture.json'))
