#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M22 scripts/25 — 殘留 HS6：用 M17 精確多項式基底重建高 ℓ 不變子空間（並核其 NA-9 宣稱）
=========================================================================================
來源（只讀，不寫 M17 目錄）：`m17_cmb_large_scale_anomalies/data/20_invariant_basis.npz`
  keys = ℓ，值 shape (m_ℓ, 2ℓ+1) complex（複球諧係數基底）

本檔：
  (1) 秩核：其基底維度 vs 本 M 之 m_ℓ 字符閉式（逐 ℓ）
  (2) NA-9 交叉核（本 M 獨立）：ℓ = 6, 10 之 span_ℝ(其基底) vs 本 M 投影算子子空間
  (3) HS6 主目的：以精確基底算 ℓ = 48..58 之 κ₃ 可達區間（解除 scripts/23 之求積精度限制）
"""
import json
import os
import sys

import numpy as np
from mpmath import mp, mpf, sqrt as msqrt
from scipy.special import gammaln, lpmv
from sympy.physics.wigner import wigner_3j

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
M17_NPZ = os.path.join(os.path.dirname(ODIR), "m17_cmb_large_scale_anomalies",
                       "data", "20_invariant_basis.npz")
CHECKS = []


def ck(tag, cond, detail=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + " :: " + detail, flush=True)
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def m_formula(ell):
    n3 = [sum(1 for m in range(1, ell + 1) if m % 3 == j) for j in range(3)]
    c3 = 1 + 2 * n3[0] - (n3[1] + n3[2])
    n0 = sum(1 for m in range(1, ell + 1) if m % 5 == 0)
    return ((2 * ell + 1) + 15 * (-1) ** ell + 20 * c3 + 12 * (2 + 5 * n0 - ell)) // 60


TERMS = {}
W3 = {}


def w3f(l1, l2, l3, m1, m2, m3):
    from math import lgamma, fsum, exp as _exp
    if abs(m1) > l1 or abs(m2) > l2 or abs(m3) > l3 or m1 + m2 + m3 != 0:
        return 0.0
    if l3 < abs(l1 - l2) or l3 > l1 + l2:
        return 0.0

    def lg(n):
        return lgamma(n + 1.0) if n >= 0 else float("inf")
    logpre = 0.5 * (lg(l1 + l2 - l3) + lg(l1 - l2 + l3) + lg(-l1 + l2 + l3) - lg(l1 + l2 + l3 + 1)
                    + lg(l1 + m1) + lg(l1 - m1) + lg(l2 + m2) + lg(l2 - m2) + lg(l3 + m3) + lg(l3 - m3))
    if logpre == float("inf"):
        return 0.0
    zmin = max(0, l2 - l3 - m1, l1 - l3 + m2)
    zmax = min(l1 + l2 - l3, l1 - m1, l2 + m2)
    if zmax < zmin:
        return 0.0
    val = fsum(((-1.0) ** z) * _exp(-(lg(z) + lg(l1 + l2 - l3 - z) + lg(l1 - m1 - z) + lg(l2 + m2 - z)
                                     + lg(l3 - l2 + m1 + z) + lg(l3 - l1 - m2 + z)))
               for z in range(zmin, zmax + 1)) * _exp(logpre)
    if (l1 - l2 - m3) % 2 != 0:
        val = -val
    return val


def terms(l):
    if l not in TERMS:
        out = []
        for m1 in range(-l, l + 1):
            for m2 in range(-l, l + 1):
                m3 = -m1 - m2
                if -l <= m3 <= l:
                    w = w3f(l, l, l, m1, m2, m3)
                    if abs(w) > 1e-14:
                        out.append((m1, m2, m3, w))
        TERMS[l] = out
    return TERMS[l]


def kappa3_batch(A, l):
    I3 = np.zeros(A.shape[0], dtype=complex)
    for m1, m2, m3, w in terms(l):
        I3 += w * (A[:, l + m1] * A[:, l + m2] * A[:, l + m3])
    I1 = np.sum(np.abs(A) ** 2, axis=1)
    num = np.real(I3) if l % 2 == 0 else np.abs(I3)
    return num / I1 ** 1.5


def cplx_to_real(a, l):
    """複球諧係數 a_m → 本 M 之實基底係數（cos/sin）：A_m = √2 Re a_m, B_m = −√2 Im a_m, A_0 = a_0"""
    c = np.zeros(2 * l + 1)
    c[l] = float(np.real(a[l]))
    for m in range(1, l + 1):
        c[l + m] = np.sqrt(2) * float(np.real(a[l + m]))
        c[l - m] = -np.sqrt(2) * float(np.imag(a[l + m]))
    return c


def real_span(Qc, l):
    """複基底 → 轉本 M 實基底後正交歸一（取 rank 對應之維度）"""
    M = np.array([cplx_to_real(v, l) for v in Qc]).T
    q, r = np.linalg.qr(M)
    keep = [i for i in range(q.shape[1]) if abs(r[i, i]) > 1e-9 * max(1.0, np.abs(r).max())]
    return q[:, keep]


dB = np.load(M17_NPZ, allow_pickle=True)
print(f"M17 基底檔 keys = {sorted(dB.keys(), key=lambda s: int(s))}", flush=True)

print("\n(1) 秩核：M17 基底維度 vs 本 M m_ℓ 公式", flush=True)
rank_ok = True
for k in dB.keys():
    l = int(k)
    if l < 2:
        continue
    shape_m = dB[k].shape[0]
    f = m_formula(l)
    flag = "✅" if shape_m == f else "❌"
    if shape_m != f:
        rank_ok = False
    print(f"   ℓ = {l:2d}：其基底 {shape_m} 維｜公式 {f}｜{flag}", flush=True)
ck("HS6-秩一致", rank_ok, "M17 基底維度逐 ℓ 等於本 M 之 m_ℓ 字符閉式 ⟹ 兩路獨立相符")

print("\n(2) NA-9 交叉核（本 M 獨立）：span_ℝ(其基底) vs 本 M 投影算子子空間", flush=True)
# 本 M 側：以「實基底 + 生成元約束」重建 ℓ=6,10 之不變子空間（與 scripts/23 同法）
PHI = (1 + msqrt(5)) / 2


def build_group():
    from itertools import permutations
    quats = [tuple(mpf(1) / 2 if (s >> i) & 1 else mpf(-1) / 2 for i in range(4)) for s in range(16)]
    for i in range(4):
        for sgn in (1, -1):
            v = [mpf(0)] * 4
            v[i] = mpf(sgn)
            quats.append(tuple(v))

    def par(p):
        n, s, p = len(p), 1, list(p)
        for i in range(n):
            while p[i] != i:
                j = p[i]
                p[i], p[j] = p[j], p[i]
                s = -s
        return s
    base = [mpf(0), mpf(1), 1 / PHI, PHI]
    for p in [q for q in permutations(range(4)) if par(q) == 1]:
        for s in range(8):
            quats.append(tuple(base[p[i]] * (1 if (s >> i) & 1 else -1) / 2 for i in range(4)))

    def canon(q):
        fq = [float(c) for c in q]
        for c in fq:
            if abs(c) > 1e-12:
                s = 1.0 if c > 0 else -1.0
                return tuple(round(s * x, 12) for x in fq)
        return tuple(fq)
    uniq = {}
    for q in quats:
        if abs(float(sum(x * x for x in q)) - 1) < 1e-12:
            uniq.setdefault(canon(q), q)
    out = []
    for q in list(uniq.values())[:60]:
        w, x, y, z = [float(t) for t in q]
        out.append(np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                             [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                             [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]]))
    return out


MATS = build_group()
NG = 96
xq, wq = np.polynomial.legendre.leggauss(NG)
phq = 2 * np.pi * np.arange(NG) / NG
CT, PH = np.meshgrid(xq, phq, indexing="ij")
W = np.outer(wq, np.full(NG, 2 * np.pi / NG)).ravel()
S_ = np.sqrt(np.maximum(0.0, 1 - CT ** 2))
XF, YF, ZF = (S_ * np.cos(PH)).ravel(), (S_ * np.sin(PH)).ravel(), CT.ravel()
PHI_F = np.arctan2(YF, XF)
YB, GR = {}, {}


def Y(l, m, ct, ph):
    am = abs(m)
    nn = np.sqrt((2 * l + 1) / (4 * np.pi) * np.exp(gammaln(l - am + 1) - gammaln(l + am + 1)))
    P = lpmv(am, l, ct)
    return nn * P if m == 0 else nn * np.sqrt(2) * P * (np.cos(am * ph) if m > 0 else np.sin(am * ph))


def ybasis(l):
    if l not in YB:
        YB[l] = np.array([Y(l, m, ZF, PHI_F) for m in range(-l, l + 1)]).T
        GR[l] = YB[l].T @ (YB[l] * W[:, None])
    return YB[l]


def Dmat(l, R):
    ybasis(l)
    pn = R.T @ np.stack([XF, YF, ZF])
    cols = [Y(l, m, np.clip(pn[2], -1, 1), np.arctan2(pn[1], pn[0])) for m in range(-l, l + 1)]
    return np.linalg.solve(GR[l], YB[l].T @ (np.array(cols).T * W[:, None]))


_orth = {}


def _order(M):
    X = np.eye(3)
    for n in range(1, 13):
        X = X @ M
        if np.allclose(X, np.eye(3), atol=1e-6):
            return n
    return 0


def _closure2(a, b, cap=200):
    def key(M):
        return tuple(np.round(M.ravel(), 8))
    seen = {key(np.eye(3))}
    frontier = [np.eye(3)]
    while frontier:
        nxt = []
        for A in frontier:
            for g in (a, b):
                B = A @ g
                k = key(B)
                if k not in seen:
                    if len(seen) > cap:
                        return len(seen)
                    seen.add(k)
                    nxt.append(B)
        frontier = nxt
    return len(seen)


GEN = None
for a in [M for M in MATS if _order(M) == 2]:
    for b in [M for M in MATS if _order(M) == 3]:
        if _closure2(a, b) == 60:
            GEN = [a, b]
            break
    if GEN:
        break


def my_fixed_real(l):
    """本 M 側：實基底 + 生成元約束 → 不變子空間（實）"""
    d = 2 * l + 1
    Mm = np.zeros((d, d))
    for g in GEN:
        D = Dmat(l, g) - np.eye(d)
        Mm += D.T @ D
    ev, evec = np.linalg.eigh((Mm + Mm.T) / 2)
    return np.real(evec[:, :m_formula(l)])


for l in (6, 10):
    Qm = my_fixed_real(l)                       # 本 M（實基底）
    Q17 = real_span(dB[str(l)].astype(complex), l)  # M17（複基底 → 本 M 實基底）
    # 兩子空間之主角（principal angles）：cos 奇異值
    sv = np.linalg.svd(Qm.T @ Q17, compute_uv=False)
    dev = float(np.max(np.abs(1 - sv)))
    print(f"   ℓ = {l:2d}：本 M 維度 {Qm.shape[1]}｜M17 實 span 維度 {Q17.shape[1]}"
          f"｜主角 cos 最小 = {sv.min():.12f} ⟹ 最大偏差 {dev:.2e}", flush=True)
    ck(f"HS6-NA9-ℓ{l}", dev < 1e-6,
       f"ℓ={l}：兩獨立構造之子空間主角偏差 {dev:.2e} ⟹ M17 NA-9『差 < 1e−9』之同類結果在本 M 獨立重現")

print("\n(3) HS6 主目的：以精確基底算 ℓ = 48..58 之 κ₃ 區間", flush=True)
J13 = json.load(open(os.path.join(DATA, "13_shape_invariants.json"), encoding="utf-8"))
sd_anchor = J13["null"]["26"]["sd"]
rng = np.random.default_rng(20270311)
res = {}
for l in [48, 50, 52, 54, 56, 58]:
    key = str(l)
    if key not in dB:
        print(f"   ℓ = {l}：M17 基底未覆蓋（至 ℓ = {max(int(k) for k in dB.keys())}）", flush=True)
        continue
    Qc = dB[key].astype(complex)
    QR = real_span(Qc, l)
    m = QR.shape[1]
    Ns = 1500
    coef = rng.normal(size=(Ns, m))
    coef /= np.linalg.norm(coef, axis=1, keepdims=True)
    vals = kappa3_batch(coef @ QR.T, l)
    sd_ext = sd_anchor * np.sqrt(53 / (2 * l + 1))
    res[l] = {"m_real": m, "min": float(vals.min()), "max": float(vals.max()),
              "width": float(vals.max() - vals.min()), "sd_extrap": float(sd_ext),
              "width_over_sd": float((vals.max() - vals.min()) / sd_ext)}
    print(f"   ℓ = {l:2d}（實 span {m} 維）：κ₃ ∈ [{vals.min():+.6f}, {vals.max():+.6f}]"
          f"｜寬 {res[l]['width']:.6f}｜寬/sd = {res[l]['width_over_sd']:.2f}", flush=True)

ck("HS6-ℓ48得區間", 48 in res and res[48]["width"] > 0,
   f"M17 基底至 ℓ=48 ⟹ 只 ℓ=48 可用；κ₃ ∈ ±{res[48]['max']:.6f}（寬/sd = {res[48]['width_over_sd']:.2f}）"
   "；ℓ=50..58 需 M17/M21 擴充基底（本 M 不代做）")
# 與 scripts/23 之求積值對比（25 為精確、23 為求積）
J23 = json.load(open(os.path.join(DATA, "23_hs5_kappa3_42_59.json"), encoding="utf-8"))
_w23 = None
for k in ("48",):
    if k in J23.get("results", {}):
        _w23 = J23["results"][k]["width"]
if _w23 is not None and 48 in res:
    _rel = abs(res[48]["width"] - _w23) / _w23
    print(f"   ℓ=48 對比：精確寬 {res[48]['width']:.6f} vs 求積寬 {_w23:.6f}（相對差 {_rel:.2%}）", flush=True)
    ck("HS6-vs-23", _rel < 0.5,
       f"ℓ=48：精確基底寬 {res[48]['width']:.2e} vs 求積寬 {_w23:.2e}（差 {_rel:.1%}）"
       "⟹ 求積於 ℓ=48 有偏差（如 scripts/23 §2.2 所述），精確值以本檔為準")
ck("HS6-判別力", all(res[l]["width_over_sd"] < 3 for l in res),
   "寬/sd 全部 < 3（max = %.2f）⟹ 高 ℓ 之 κ₃ 仍保留判別力"
   % max(res[l]["width_over_sd"] for l in res))

npass = sum(1 for _, ok, _ in CHECKS if ok)
print(f"\n=== scripts/25：{npass} PASS ／ {len(CHECKS) - npass} FAIL ===")
out = {"basis_keys": sorted(int(k) for k in dB.keys()), "results": {str(k): v for k, v in res.items()},
       "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in CHECKS],
       "n_pass": npass, "n_fail": len(CHECKS) - npass}
with open(os.path.join(DATA, "25_hs6_exact_basis.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("EXIT = " + ("0" if npass == len(CHECKS) else "1"))
sys.exit(0 if npass == len(CHECKS) else 1)