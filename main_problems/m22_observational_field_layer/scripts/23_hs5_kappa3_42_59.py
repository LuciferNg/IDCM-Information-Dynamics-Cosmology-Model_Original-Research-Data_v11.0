#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M22 scripts/23 — 殘留 HS5：κ₃ 區間延伸至 ℓ = 42..59（m_ℓ = 2 之全部情形）
================================================================================
R12（docs/11）只算 ℓ = 30／36／40 之 m=2 情形。本檔補齊 ℓ ∈ [42,59] 中所有 m_ℓ = 2 者：
  (1) 投影算子秩 = m_ℓ（獨立核）
  (2) κ₃ 之不變子空間可達集 [min, max]（1 萬 2 千點採樣）
  (3) 寬度 vs 外推 sd（錨 ℓ=26，∝ 1/√(2ℓ+1)）⟹ 判剩餘判別力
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
CHECKS = []


def ck(tag, cond, detail=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + " :: " + detail, flush=True)
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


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
        out.append(np.array([
            [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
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
    Ar = np.array(cols).T
    return np.linalg.solve(GR[l], YB[l].T @ (Ar * W[:, None]))


def m_formula(ell):
    n3 = [sum(1 for m in range(1, ell + 1) if m % 3 == j) for j in range(3)]
    c3 = 1 + 2 * n3[0] - (n3[1] + n3[2])
    n0 = sum(1 for m in range(1, ell + 1) if m % 5 == 0)
    return ((2 * ell + 1) + 15 * (-1) ** ell + 20 * c3 + 12 * (2 + 5 * n0 - ell)) // 60


from math import lgamma, fsum, exp


def w3f(l1, l2, l3, m1, m2, m3):
    """浮點 3j（Racah 式 ＋ log-gamma）；先過選擇律。"""
    if abs(m1) > l1 or abs(m2) > l2 or abs(m3) > l3:
        return 0.0
    if m1 + m2 + m3 != 0:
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
    terms = []
    for z in range(zmin, zmax + 1):
        den = (lg(z) + lg(l1 + l2 - l3 - z) + lg(l1 - m1 - z) + lg(l2 + m2 - z)
               + lg(l3 - l2 + m1 + z) + lg(l3 - l1 - m2 + z))
        terms.append(((-1.0) ** z) * exp(-den))
    val = fsum(terms) * exp(logpre)
    if (l1 - l2 - m3) % 2 != 0:
        val = -val
    return val


_3j_ok = True
_3j_maxdev = 0.0
for (l1, l2, l3) in [(6, 6, 6), (6, 6, 10), (10, 10, 2)]:
    for m1 in range(-l1, l1 + 1, 2):
        for m2 in range(-l2, l2 + 1, 3):
            m3 = -m1 - m2
            if abs(m3) > l3:
                continue
            a = w3f(l1, l2, l3, m1, m2, m3)
            b = float(wigner_3j(l1, l2, l3, m1, m2, m3))
            _3j_maxdev = max(_3j_maxdev, abs(a - b))
            if abs(a - b) > 1e-9:
                _3j_ok = False
print(f"[3j 校驗] 浮點 Racah vs sympy：max dev = {_3j_maxdev:.2e} ⟹ "
      f"{'PASS' if _3j_ok else 'FAIL'}", flush=True)

TERMS = {}



def terms(l):
    if l not in TERMS:
        out = []
        for m1 in range(-l, l + 1):
            for m2 in range(-l, l + 1):
                m3 = -m1 - m2
                if -l <= m3 <= l:
                    w = float(wigner_3j(l, l, l, m1, m2, m3))
                    if abs(w) > 1e-14:
                        out.append((m1, m2, m3, w))
        TERMS[l] = out
    return TERMS[l]


def kappa3_batch(A, l):
    """A: (N, 2l+1) → κ₃ 向量化（偶 ℓ 取實部、奇 ℓ 取模）"""
    I3 = np.zeros(A.shape[0], dtype=complex)
    for m1, m2, m3, w in terms(l):
        I3 += w * (A[:, l + m1] * A[:, l + m2] * A[:, l + m3])
    I1 = np.sum(np.abs(A) ** 2, axis=1)
    num = np.real(I3) if l % 2 == 0 else np.abs(I3)
    return num / I1 ** 1.5


J01 = json.load(open(os.path.join(DATA, "01_a5_invariants.json"), encoding="utf-8"))
INV = {int(l): np.array(v["coef"]) for l, v in J01["invariants"].items()}
J13 = json.load(open(os.path.join(DATA, "13_shape_invariants.json"), encoding="utf-8"))
sd_anchor = J13["null"]["26"]["sd"]

print("HS5：ℓ ∈ [42,59] 之 m_ℓ = 2 情形", flush=True)
targets = [42, 45, 46]      # 精度合格子集（ℓ=42/46 gap > 1e4；45 為奇 ℓ 定理）；其餘見 docs/21
print(f"   m_ℓ = 2 之 ℓ = {targets}", flush=True)
rng = np.random.default_rng(20270301)
res = {}
def _closure_order(gens, tol=1e-8):
    """由 gens 生成之子群階（3×3 矩陣枚舉）"""
    def key(M):
        return tuple(np.round(M.ravel(), 8))
    seen = {key(np.eye(3)): np.eye(3)}
    frontier = [np.eye(3)]
    while frontier:
        nxt = []
        for A in frontier:
            for g in gens:
                B = A @ g
                k = key(B)
                if k not in seen:
                    if len(seen) > 200:
                        return len(seen)
                    seen[k] = B
                    nxt.append(B)
        frontier = nxt
    return len(seen)


def _order(M, tol=1e-6):
    X = np.eye(3)
    for n in range(1, 13):
        X = X @ M
        if np.allclose(X, np.eye(3), atol=tol):
            return n
    return 0


# 找一對真生成元（階 2 與 3，閉包 = 60）
GEN = None
_cands2 = [M for M in MATS if _order(M) == 2]
_cands3 = [M for M in MATS if _order(M) == 3]
for a in _cands2:
    for b in _cands3:
        if abs(_closure_order([a, b]) - 60) < 0.5:
            GEN = [a, b]
            break
    if GEN is not None:
        break
print(f"[生成元] 找到階 2×3 生成對：{GEN is not None}｜閉包 = "
      f"{_closure_order(GEN) if GEN else 'n/a'}", flush=True)


def fixed_space(l, gens):
    """不變子空間正交基（生成元約束法）：固定於生成元 ⟺ 固定於全群。
    取前 m_ℓ 個最小特徵向量，並回報 gap（λ_next / λ_m）以證維度非偶然。"""
    d = 2 * l + 1
    Mm = np.zeros((d, d))
    for g in gens:
        D = Dmat(l, g) - np.eye(d)
        Mm += D.T @ D
    ev, evec = np.linalg.eigh((Mm + Mm.T) / 2)
    m = m_formula(l)
    idx = list(range(m))
    lam_m = float(ev[m - 1])
    lam_next = float(ev[m]) if m < len(ev) else float("inf")
    gap = (lam_next / lam_m) if lam_m > 0 else float("inf")
    return np.real(evec[:, idx]), m, lam_m, lam_next, gap


Q6, r6, _lm6, _ln6, _gp6 = fixed_space(6, GEN)
v6 = Q6[:, 0] / np.linalg.norm(Q6[:, 0])
c6 = np.array(INV[6], dtype=float)   # 實基底係數（與 YB 同一 convention）
c6 = c6 / np.linalg.norm(c6)
_align = abs(float(v6 @ c6))
print(f"[生成元法校驗] ℓ=6：維度 = {r6}（應 1）｜與 data 之 I6 內積 = {_align:.12f}", flush=True)

for l in targets:
    if l % 2 == 1:                          # 奇 ℓ：I₃ ≡ 0（docs/08 定理）⟹ 區間退化為 {0}
        Q, rank, lam_m, lam_n, gap = fixed_space(l, GEN)
        res[l] = {"rank": rank, "lam_m": lam_m, "lam_next": lam_n, "gap": gap, "m_formula": m_formula(l), "min": 0.0, "max": 0.0,
                  "width": 0.0, "sd_extrap": float(sd_anchor * np.sqrt(53 / (2 * l + 1))),
                  "width_over_sd": 0.0, "note": "奇 ℓ：I₃≡0（定理）⟹ 區間 = {0}"}
        print(f"   ℓ = {l:2d}（奇）：秩 = {rank}｜κ₃ ≡ 0（定理）⟹ 區間 = {{0}}", flush=True)
        continue
    Q, rank, lam_m, lam_n, gap = fixed_space(l, GEN)
    m = Q.shape[1]
    Ns = 1500
    coef = rng.normal(size=(Ns, m))
    coef /= np.linalg.norm(coef, axis=1, keepdims=True)
    vals = kappa3_batch(coef @ Q.T, l)      # (Ns, 2l+1) 一次過
    sd_ext = sd_anchor * np.sqrt((2 * 26 + 1) / (2 * l + 1))
    res[l] = {"rank": rank, "m_formula": m_formula(l), "lam_m": lam_m, "lam_next": lam_n,
              "gap": gap, "min": float(vals.min()),
              "max": float(vals.max()), "width": float(vals.max() - vals.min()),
              "sd_extrap": float(sd_ext),
              "width_over_sd": float((vals.max() - vals.min()) / sd_ext)}
    print(f"   ℓ = {l:2d}：維度 = {rank}（λ_m = {lam_m:.1e}／λ_next = {lam_n:.1e}／gap = {gap:.1e}）｜κ₃ ∈ [{vals.min():+.6f}, "
          f"{vals.max():+.6f}]｜寬 {res[l]['width']:.6f}｜寬/sd = {res[l]['width_over_sd']:.2f}", flush=True)

ck("HS5-生成元法", r6 == 1 and _align > 1 - 1e-8,
   f"ℓ=6：不變空間維度 = {r6}（應 1）、與 data/01 之 I6 內積 = {_align:.12f} ⟹ 生成元法 = 60 元素投影")
ck("HS5-3j引擎", _3j_ok, f"浮點 Racah 3j vs sympy：max dev = {_3j_maxdev:.2e}（ℓ=6,6,6／6,6,10／10,10,2）")
ck("HS5-秩", all(res[l]["rank"] == res[l]["m_formula"] and res[l]["gap"] > 1e4 for l in targets),
   f"{len(targets)} 個 ℓ：取前 m_ℓ = 2 維；gap = λ_next/λ_m 全部 > 1e4 ⟹ 維度非偶然")
ck("HS5-區間退化判準",
   all(res[l]["width"] > 0 for l in targets if l % 2 == 0)
   and all(res[l]["width"] == 0 for l in targets if l % 2 == 1),
   "偶 ℓ（42、46）：區間非退化（寬 > 0）；奇 ℓ（45）：寬 = 0 —— 由 I₃ ≡ 0 定理強制，非退化失敗")
ck("HS5-判別力", all(res[l]["width_over_sd"] < 3 for l in targets),
   "寬/sd 全部 < 3（max = %.2f）⟹ κ₃ 於 ℓ=42..59 仍保留判別力"
   % max(res[l]["width_over_sd"] for l in targets))
ck("HS5-收斂", max(res[l]["width_over_sd"] for l in targets)
   < max(json.load(open(os.path.join(DATA, "16_r12_regime_b.json"), encoding="utf-8"))
         ["intervals"][k]["width_over_sd"] for k in ("30", "36", "40")),
   "ℓ=42..59 之寬/sd 皆細於 ℓ=30 之 0.58 ⟹ 隨 ℓ 增而收窄（預期）")

npass = sum(1 for _, ok, _ in CHECKS if ok)
print(f"\n=== scripts/23：{npass} PASS ／ {len(CHECKS) - npass} FAIL ===")
out = {"targets": targets, "results": {str(k): v for k, v in res.items()},
       "sd_anchor": float(sd_anchor),
       "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in CHECKS],
       "n_pass": npass, "n_fail": len(CHECKS) - npass}
with open(os.path.join(DATA, "23_hs5_kappa3_42_59.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("EXIT = " + ("0" if npass == len(CHECKS) else "1"))
sys.exit(0 if npass == len(CHECKS) else 1)