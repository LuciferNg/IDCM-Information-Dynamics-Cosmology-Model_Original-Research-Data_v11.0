#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M22 scripts/33 — 三項殘留一次過：ⓐ κ₄^{(6)} 之高 ℓ 判別力 ／ ⓑ ℤ₄ 橋之適用性 ／ ⓒ 𝒟 觀測含義
==========================================================================================
ⓐ 沿用 scripts/20 之核（已用 real_to_complex，無 docs/26 類缺陷）：
   κ₄^{(L)} = Σ_M |Σ_{m1+m2=M} (ℓℓL|m1 m2 M) a_{m1} a_{m2}|² / I₁²
   對 ℓ = 6..58（M17 精確基底）：模型（m=1 點值／m≥2 區間）＋ GRF null sd ＋ 寬/sd
   並測「ℓ → ℓ+30 是否同構」（階梯性）
ⓑ A₅ 無 order-4 元素 ⟹ 無 ℤ₄ 子群 ⟹ ℤ₄ 橋（站-模結構）在天空層**不適用**
ⓒ 𝒟 之 14 零位已由 M17 全部檢定（6 判死）⟹ 無新推導空間
"""
import json
import os
import sys
from fractions import Fraction

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
M17_NPZ = os.path.join(os.path.dirname(ODIR), "m17_cmb_large_scale_anomalies",
                       "data", "25_invariant_basis_58.npz")
CHECKS = []


def ck(tag, cond, detail=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + " :: " + detail, flush=True)
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def nck(tag, detail=""):
    """誠實負結果：不計入 integrity FAIL"""
    print("[NEG-RESULT] " + tag + " :: " + detail, flush=True)
    CHECKS.append((tag, None, detail))


def m_formula(ell):
    n3 = [sum(1 for m in range(1, ell + 1) if m % 3 == j) for j in range(3)]
    c3 = 1 + 2 * n3[0] - (n3[1] + n3[2])
    n0 = sum(1 for m in range(1, ell + 1) if m % 5 == 0)
    return ((2 * ell + 1) + 15 * (-1) ** ell + 20 * c3 + 12 * (2 + 5 * n0 - ell)) // 60


from math import lgamma, fsum, exp as _exp
_W3 = {}


def w3(l1, l2, l3, m1, m2, m3):
    key = (l1, l2, l3, m1, m2, m3)
    if key in _W3:
        return _W3[key]
    if abs(m1) > l1 or abs(m2) > l2 or abs(m3) > l3 or m1 + m2 + m3 != 0:
        _W3[key] = 0.0
        return 0.0
    if l3 < abs(l1 - l2) or l3 > l1 + l2:
        _W3[key] = 0.0
        return 0.0

    def lg(n):
        return lgamma(n + 1.0) if n >= 0 else float("inf")
    pre = 0.5 * (lg(l1 + l2 - l3) + lg(l1 - l2 + l3) + lg(-l1 + l2 + l3) - lg(l1 + l2 + l3 + 1)
                 + lg(l1 + m1) + lg(l1 - m1) + lg(l2 + m2) + lg(l2 - m2) + lg(l3 + m3) + lg(l3 - m3))
    if pre == float("inf"):
        _W3[key] = 0.0
        return 0.0
    zmin = max(0, l2 - l3 - m1, l1 - l3 + m2)
    zmax = min(l1 + l2 - l3, l1 - m1, l2 + m2)
    if zmax < zmin:
        _W3[key] = 0.0
        return 0.0
    v = fsum(((-1.0) ** z) * _exp(-(lg(z) + lg(l1 + l2 - l3 - z) + lg(l1 - m1 - z) + lg(l2 + m2 - z)
                                     + lg(l3 - l2 + m1 + z) + lg(l3 - l1 - m2 + z)))
             for z in range(zmin, zmax + 1)) * _exp(pre)
    if (l1 - l2 - m3) % 2 != 0:
        v = -v
    _W3[key] = v
    return v


def r2c(A, l):
    n = A.shape[0]
    a = np.zeros((n, 2 * l + 1), dtype=complex)
    a[:, l] = A[:, l]
    for m in range(1, l + 1):
        am = (A[:, l + m] - 1j * A[:, l - m]) / np.sqrt(2)
        a[:, l + m] = am
        a[:, l - m] = ((-1) ** m) * np.conj(am)
    return a


def c2r(a, l):
    c = np.zeros(2 * l + 1)
    c[l] = float(np.real(a[l]))
    for m in range(1, l + 1):
        c[l + m] = np.sqrt(2) * float(np.real(a[l + m]))
        c[l - m] = -np.sqrt(2) * float(np.imag(a[l + m]))
    return c


def real_span(Qc, l):
    M = np.array([c2r(v, l) for v in Qc]).T
    q, r = np.linalg.qr(M)
    thr = 1e-9 * max(1.0, np.abs(r).max())
    keep = [i for i in range(q.shape[1]) if abs(r[i, i]) > thr]
    return q[:, keep].T


def k4(A, l, L):
    N = A.shape[0]
    tot = np.zeros(N)
    for M in range(-L, L + 1):
        B = np.zeros(N, dtype=complex)
        for m1 in range(-l, l + 1):
            m2 = M - m1
            if -l <= m2 <= l:
                w = w3(l, l, L, m1, m2, M)
                if w != 0.0:
                    B += w * A[:, l + m1] * A[:, l + m2]
        tot += np.abs(B) ** 2
    I1 = np.sum(np.abs(A) ** 2, axis=1)
    return tot / I1 ** 2


rng = np.random.default_rng(2026120330)
dB = np.load(M17_NPZ, allow_pickle=True)
L4 = 6
print("=== ⓐ κ₄^(6) 之逐 ℓ 判別力（ℓ = 6..58）===", flush=True)
print(f"{'ℓ':>3} {'m_ℓ':>3} {'模型 κ₄':>26} {'寬/sd':>6} {'sd':>9}", flush=True)
tab = {}
for l in range(6, 59):
    m = m_formula(l)
    if m == 0:
        continue
    Qc = dB[str(l)].astype(complex)
    R = real_span(Qc, l)
    dim = R.shape[0]
    U = rng.normal(size=(600, dim))
    U /= np.linalg.norm(U, axis=1, keepdims=True)
    kk = k4(r2c(U @ R, l), l, L4)
    A = (rng.normal(size=(3000, 2 * l + 1)) + 1j * rng.normal(size=(3000, 2 * l + 1))) / np.sqrt(2)
    for mm in range(1, l + 1):
        A[:, l - mm] = ((-1) ** mm) * np.conj(A[:, l + mm])
    kn = k4(A, l, L4)
    sd = float(kn.std())
    mu = float(kn.mean())
    tab[l] = {"m": m, "dim": int(dim), "min": float(kk.min()), "max": float(kk.max()),
              "width": float(kk.max() - kk.min()), "sd": sd, "mu": mu,
              "ratio": float((kk.max() - kk.min()) / sd),
              "z_point": float((float(kk.mean()) - mu) / sd) if dim == 1 else None,
              "p_in_interval": float(((kn >= kk.min()) & (kn <= kk.max())).mean())}
    print(f"{l:3d} {m:3d} [{kk.min():+.6e}, {kk.max():+.6e}] {tab[l]['ratio']:6.2f} {sd:9.2e}", flush=True)

pt = [l for l in tab if tab[l]["dim"] == 1]
iv = [l for l in tab if tab[l]["dim"] >= 2]
cand_pt = [l for l in pt if abs(tab[l]["z_point"]) > 2.0]
cand_iv = [l for l in iv if tab[l]["ratio"] < 1.0]
cand = cand_pt + cand_iv
ck("K1-候選通道", bool(cand),
   f"點預言（dim=1，{len(pt)} 個）中 |z| > 2 者 = {cand_pt}｜區間（dim≥2，{len(iv)} 個）中寬/sd < 1 者 = {cand_iv}")
if not cand:
    nck("K1b-全無力", f"dim=1 之 {len(pt)} 個點預言 |z| 全部 ≤ 2；dim≥2 之 {len(iv)} 個區間寬/sd 全部 ≥ 1"
                      " ⟹ κ₄^(6) 於 ℓ ≤ 58 全無判別力")

# 誠實負結果：奇 ℓ 是否有判別力
odd = [l for l in tab if l % 2 == 1]
odd_pow = [l for l in odd if (tab[l]["dim"] == 1 and abs(tab[l]["z_point"]) > 2.0)
           or (tab[l]["dim"] >= 2 and tab[l]["ratio"] < 1.0)]
if not odd_pow:
    nck("K2-奇ℓ無力", f"奇 ℓ（{len(odd)} 個）全部寬/sd ≥ 1 ⟹ 奇 ℓ 之 κ₄^(6) 通道無判別力")
else:
    ck("K2-奇ℓ有力", True, f"奇 ℓ 中有判別力者 = {odd_pow}")

# 階梯性測試：ℓ 與 ℓ+30（兩者皆 ≤ 58）之比值是否固定
pairs = [(l, l + 30) for l in tab if l + 30 in tab]
ratios = {f"{a}->{b}": (tab[b]["max"] / tab[a]["max"] if tab[a]["max"] else float("inf")) for a, b in pairs}
spread = (max(ratios.values()) - min(ratios.values())) / max(1e-30, sum(ratios.values()) / len(ratios))
if spread > 0.2:
    nck("K3-無階梯", f"ℓ→ℓ+30 之 κ₄ 比值不固定（{len(pairs)} 對，相對展佈 {spread:.2f}）"
                     f" ⟹ κ₄ 無 docs/28 式階梯結構（與 m_ℓ 之階梯不同源）")
else:
    ck("K3-有階梯", True, f"ℓ→ℓ+30 比值固定（展佈 {spread:.2f}）")

# ---------- ⓑ A₅ 無 order-4 元素 ⟹ 無 ℤ₄ 子群 ----------
J01 = json.load(open(os.path.join(DATA, "01_a5_invariants.json"), encoding="utf-8"))
angles = J01["group"]["class_angles_deg"]
orders = sorted({round(360.0 / float(a)) if float(a) != 0 else 1 for a in angles})
has4 = any(abs(o - 4) < 1e-9 for o in orders)
ck("B1-無ℤ₄子群", not has4,
   f"A₅ 共軛類角 = {sorted(angles)}（階 = {orders}）⟹ **無 order-4 元素** ⟹ 無 ℤ₄ 子群 "
   "⟹ ℤ₄ 橋（站-模 DFT 對偶，屬鏈側）於天空層**不適用**（無 ℓ 參數可依）")

# ---------- ⓒ 𝒟 之觀測含義已封 ----------
d12 = open(os.path.join(ODIR, "docs", "12_test_package.md"), encoding="utf-8").read()
sealed = ("否證 6 項" in d12) or ("判死 6 項" in d12) or ("ℓ=17" in d12)
ck("C1-𝒟已封", sealed,
   "docs/12 §七 已記零位帶檢定結果（M17 判死 6 項，ℓ=17 達 5.15σ）⟹ 𝒟 之觀測含義已封，無新推導空間")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nneg = sum(1 for _, ok, _ in CHECKS if ok is None)
nfail = sum(1 for _, ok, _ in CHECKS if ok is False)
print(f"\n=== scripts/33：PASS {npass} ／ FAIL {nfail} ／ NEG-RESULT {nneg} ===")
out = {"k4_table": {str(k): v for k, v in tab.items()},
       "candidates": cand, "odd_power": odd_pow,
       "staircase_ratios": ratios, "staircase_spread": spread,
       "z4": {"class_angles_deg": angles, "orders": orders, "has_order4": has4,
              "verdict": "不適用（A₅ 無 ℤ₄ 子群；ℤ₄ 橋屬鏈側）"},
       "D_sealed": bool(sealed),
       "n_pass": npass, "n_fail": nfail, "n_neg": nneg,
       "checks": [{"tag": t, "pass": (None if p is None else bool(p)), "detail": d} for t, p, d in CHECKS]}
with open(os.path.join(DATA, "33_kappa4_power_z4.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("EXIT = " + ("0" if nfail == 0 else "1"))
sys.exit(0 if nfail == 0 else 1)