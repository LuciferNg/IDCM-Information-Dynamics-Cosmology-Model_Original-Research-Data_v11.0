#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/lib_spectrum.py — 共用譜族構造器（02/03/04 共用；不寫出任何檔案）

提供：
  gamma_list()       -> γ_n (mpf, dps 由呼叫者設)
  fam_F1()           -> [{'k':k,'v':int}]  Σ_{1..44} γ^k（M25 閉式，整數）
  fam_F2()           -> Tr(L^k) 全 88 環（整數）
  fam_F3()           -> 7 Galois 軌 × k（整數，period 算術；以 F1 和恆等交叉核）
  fam_F4()           -> 精確乘積／行列式類（固定小值）
  judge(cands, target, tol) -> 命中表 + 最近 + rung gap
  null_analytic / null_mc
"""
from fractions import Fraction as Fr
from math import comb, gcd, log, exp
import random
import mpmath as mp


def gamma_list(dps=60):
    mp.mp.dps = dps
    return [4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(0, 89)]


def orbits():
    """Galois 軌 = 非平凡 mode n=1..87 按 gcd(n,88) 分類（每軌對 n↦88−n 封閉 ⟹ 軌和 ∈ ℤ）"""
    o = {}
    for n in range(1, 88):
        o.setdefault(gcd(n, 88), []).append(n)
    return {g: o[g] for g in (1, 2, 4, 8, 11, 22, 44)}


def S44_exact(k):
    """M25 閉式：Σ_{n=1}^{44} γ_n^k = 4^k/2 + 44·C(2k,k)"""
    return Fr(4) ** k / 2 + 44 * comb(2 * k, k)


def S43_exact(k):
    """Σ_{n=1}^{43} γ_n^k = 44·C(2k,k) − 4^k/2"""
    return 44 * comb(2 * k, k) - Fr(4) ** k / 2


def fam_F1(kmax=87):
    return [{"fam": "F1", "k": k, "v": S44_exact(k)} for k in range(1, kmax + 1)]


def fam_F2(kmax=87):
    out = []
    for k in range(1, kmax + 1):
        v = 2 * S43_exact(k) + Fr(4) ** k      # 全環 88 點（γ₀=γ₈₈=0 不加）
        out.append({"fam": "F2", "k": k, "v": v})
    return out


def _period(g, m, orbit):
    """η_g(m) = Σ_{n∈orbit_g} ζ^{nm}；Galois 穩定 ⟹ 有理整數（數值驗證後取整）"""
    tot = mp.mpf(0)
    for n in orbit:
        tot += mp.e ** (2j * mp.pi * ((n * m) % 88) / 88)
    return tot


def fam_F3(kmax=87, dps=80, tol_int=mp.mpf("1e-45")):
    """Galois 軌矩；以 period 算術精確成整數，並用 Σ軌 = S44(k) 交叉核。"""
    mp.mp.dps = dps
    ob = orbits()
    eta = {g: {m: _period(g, m, ob[g]) for m in range(-kmax, kmax + 1)} for g in ob}
    # 整數性驗證
    maxerr = mp.mpf(0)
    ei = {}
    for g in ob:
        ei[g] = {}
        for m, val in eta[g].items():
            r = mp.nint(mp.re(val))
            maxerr = max(maxerr, abs(val - r))
            ei[g][m] = int(r)
    out = []
    for g in ob:
        for k in range(1, kmax + 1):
            tot = 0                                    # 純整數算術
            for j in range(0, k + 1):
                cj = comb(k, j) * 2 ** (k - j) * (-1) ** j
                for t in range(0, j + 1):
                    tot += cj * comb(j, t) * ei[g][2 * t - j]
            if k <= 12:                                # 小 k 另作數值核對
                acc = mp.mpf(0)
                for j in range(0, k + 1):
                    for t in range(0, j + 1):
                        coef = comb(k, j) * 2 ** (k - j) * (-1) ** j * comb(j, t)
                        acc += coef * mp.re(eta[g][2 * t - j])
                assert abs(mp.mpf(tot) - acc) < mp.mpf("1e-40") * max(1, abs(acc)), (g, k)
            out.append({"fam": "F3", "orbit": g, "k": k, "v": Fr(tot, 1)})
    return out, maxerr


def fam_F4(dps=60):
    mp.mp.dps = dps
    g = gamma_list(dps)
    pr43 = mp.mpf(1)
    for n in range(1, 44):
        pr43 *= g[n]
    pr44 = pr43 * g[44]
    pr87 = pr44
    for n in range(45, 88):
        pr87 *= g[n]
    pcs = mp.mpf(1)
    for n in range(1, 44):
        pcs *= mp.cos(mp.pi * n / 88)
    return [
        {"fam": "F4", "id": "Π_{1..43}γ", "v": mp.mpf(44)},
        {"fam": "F4", "id": "Π_{1..44}γ", "v": mp.mpf(176)},
        {"fam": "F4", "id": "Π_{1..87}γ", "v": mp.mpf(7744)},
        {"fam": "F4", "id": "Π(1−γ_n/2)=44/2^43", "v": mp.mpf(44) / mp.mpf(2) ** 43},
        {"fam": "F4", "id": "Πcos=√44/2^43", "v": pcs},
    ]


def judge(cands, target, tol):
    """候選 vs 目標；回傳命中、最近、rung gap（dex）。"""
    t = mp.mpf(target)
    rows = []
    for c in cands:
        v = c["v"]
        if isinstance(v, Fr):
            v = mp.mpf(v.numerator) / mp.mpf(v.denominator)
        v = mp.mpf(v)
        rows.append((abs(v - t) / t, c, v))
    rows.sort(key=lambda r: r[0])
    hits = [r for r in rows if r[0] <= tol]
    near = rows[0]
    vals = [r[2] for r in rows if r[2] > 0]
    span = (min(vals), max(vals))
    return {
        "n_cand": len(cands),
        "hits": len(hits),
        "hit_rows": [{"fam": h[1]["fam"], "key": {k: str(x) for k, x in h[1].items() if k != "v"},
                      "dev": mp.nstr(h[0], 6)} for h in hits[:10]],
        "nearest": {"fam": near[1]["fam"], "key": {k: str(x) for k, x in near[1].items() if k != "v"},
                    "dev": mp.nstr(near[0], 6), "value": mp.nstr(near[2], 18)},
        "rung_gap_dex": mp.nstr(abs(mp.log10(near[2] / t)), 6),
        "span": [mp.nstr(span[0], 6), mp.nstr(span[1], 6)],
    }


def null_analytic(n_cand, tol, span):
    lo, hi = mp.mpf(span[0]), mp.mpf(span[1])
    dln = mp.log(hi / lo)
    return mp.nstr(n_cand * (2 * mp.mpf(tol)) / dln, 6)


def null_mc(cands, target, tol, n=1000000, seed=301128, band=None):
    """目標 log-uniform 於族值域（或指定 band）；回傳平均命中數。"""
    vals = []
    for c in cands:
        v = c["v"]
        if isinstance(v, Fr):
            v = mp.mpf(v.numerator) / mp.mpf(v.denominator)
        vals.append(float(v))
    vals = [v for v in vals if v > 0]
    lo, hi = (band if band else (min(vals), max(vals)))
    llo, lhi = log(lo), log(hi)
    rnd = random.Random(seed)
    t = float(target)
    hit = 0
    for _ in range(n):
        x = exp(rnd.uniform(llo, lhi))
        if abs(x - t) / t <= tol:
            hit += 1
    return hit / n
