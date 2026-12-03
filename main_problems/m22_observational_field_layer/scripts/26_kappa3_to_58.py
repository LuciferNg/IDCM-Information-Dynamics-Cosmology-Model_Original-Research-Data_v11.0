#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M22 scripts/26 — HS5／HS6 收官：κ₃ 可達集至 ℓ = 58（用 M17 精確基底，全 ℓ≤58 覆蓋）
==================================================================================
來源（只讀，不寫 M17 目錄）：`m17/data/25_invariant_basis_58.npz`（鍵 = ℓ，值 = (dim, 2ℓ+1) 複基底，ℓ=0..58）

判詞目標：
  (1) 秩核：其基底維度 vs 本 M 之 m_ℓ 字符閉式（ℓ = 0..58）
  (2) 維數 ≥ 2 之 ℓ（以 m_ℓ 公式為準）：κ₃ 之**可達區間**（子空間集合泛函，無選擇任意性）
  (3) 維數 = 1 之 ℓ：κ₃ 之**點值**（該 ℓ 不變場唯一 ⟹ 唯一值）
  (4) 與本 M 求積法（scripts/23）於 ℓ=42/46/48 之交叉核（證明精確法取代求積法）
  (5) 判別力：寬/sd（sd 由 GRF 對 2ℓ+1 之外推，sd(ℓ) = sd₂₆·sqrt(53/(2ℓ+1))）
"""
import json
import os
import sys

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


def m_formula(ell):
    n3 = [sum(1 for m in range(1, ell + 1) if m % 3 == j) for j in range(3)]
    c3 = 1 + 2 * n3[0] - (n3[1] + n3[2])
    n0 = sum(1 for m in range(1, ell + 1) if m % 5 == 0)
    return ((2 * ell + 1) + 15 * (-1) ** ell + 20 * c3 + 12 * (2 + 5 * n0 - ell)) // 60


# ---- 3j（浮點 Racah；與 sympy 交叉核見 scripts/23）----
from math import lgamma, fsum, exp as _exp


def w3f(l1, l2, l3, m1, m2, m3):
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


TERMS = {}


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
    """複球諧係數 → 本 M 實基底（cos/sin）：A_m = √2 Re a_m, B_m = −√2 Im a_m, A_0 = a_0"""
    c = np.zeros(2 * l + 1)
    c[l] = float(np.real(a[l]))
    for m in range(1, l + 1):
        c[l + m] = np.sqrt(2) * float(np.real(a[l + m]))
        c[l - m] = -np.sqrt(2) * float(np.imag(a[l + m]))
    return c


def real_span(Qc, l, tol_exp=1e-9):
    M = np.array([cplx_to_real(v, l) for v in Qc]).T
    q, r = np.linalg.qr(M)
    thr = tol_exp * max(1.0, np.abs(r).max())
    keep = [i for i in range(q.shape[1]) if abs(r[i, i]) > thr]
    return q[:, keep]


dB = np.load(M17_NPZ, allow_pickle=True)
LELL = sorted(int(k) for k in dB.keys())
print(f"M17 基底檔：ℓ = {LELL[0]}..{LELL[-1]}（{len(LELL)} 個）", flush=True)

# (1) 秩核
rank_bad = []
for l in LELL:
    if l < 2:
        continue
    if dB[str(l)].shape[0] != m_formula(l):
        rank_bad.append(l)
ck("HS5-秩全等", len(rank_bad) == 0,
   f"ℓ=2..58（{sum(1 for l in LELL if l >= 2)} 個）之基底維度 = 本 M m_ℓ 閉式；不符 = {rank_bad or '無'}")

# (2)(3) κ₃ 可達集
J13 = json.load(open(os.path.join(DATA, "13_shape_invariants.json"), encoding="utf-8"))
SD26 = float(J13["null"]["26"]["sd"])
rng = np.random.default_rng(2026120300)
res = {}
NS = 1200
for l in LELL:
    if l < 2:
        continue
    QR = real_span(dB[str(l)].astype(complex), l)
    m = QR.shape[1]
    coef = rng.normal(size=(NS, m))
    coef /= np.linalg.norm(coef, axis=1, keepdims=True)
    vals = kappa3_batch(coef @ QR.T, l)
    sd = SD26 * np.sqrt(53.0 / (2 * l + 1))
    res[l] = {"m_formula": m_formula(l), "m_real": int(m),
              "min": float(vals.min()), "max": float(vals.max()),
              "width": float(vals.max() - vals.min()),
              "sd": float(sd), "width_over_sd": float((vals.max() - vals.min()) / sd)}
    kind = "點" if m == 1 else "區間"
    print(f"   ℓ = {l:2d}：實維度 {m}（公式 {m_formula(l)}）⟹ {kind}"
          f"｜κ₃ ∈ [{vals.min():+.6f}, {vals.max():+.6f}]｜寬 {res[l]['width']:.6f}"
          f"｜寬/sd = {res[l]['width_over_sd']:.2f}", flush=True)

dims = [l for l in res if res[l]["m_formula"] >= 2]
d1 = [l for l in res if res[l]["m_formula"] == 1]
ck("HS5-維度≥2清單", sorted(dims) == [30, 36, 40, 42, 45, 46, 48, 50, 51, 52, 54, 55, 56, 57, 58],
   f"m_ℓ ≥ 2 之 ℓ（≤58）= {sorted(dims)} ⟹ 與 M17 交付 §⑤ 之清單逐項相符")
ck("HS5-奇ℓ零", all(abs(res[l]["min"]) < 1e-12 and abs(res[l]["max"]) < 1e-12
                  for l in res if l % 2 == 1),
   "奇 ℓ：κ₃ ≡ 0（I₃ ≡ 0 定理，全部機器零）")
ck("HS5-偶ℓ窄", all(res[l]["width_over_sd"] < 1.0 for l in res
                  if l % 2 == 0 and res[l]["m_formula"] >= 2),
   "偶 ℓ 且維度 ≥ 2：寬/sd 全部 < 1 ⟹ 區間尖锐（max = %.2f）"
   % max(res[l]["width_over_sd"] for l in res if l % 2 == 0 and res[l]["m_formula"] >= 2))

# (4) 與求積法交叉核（scripts/23 之 ℓ=42/46/48）
J23 = json.load(open(os.path.join(DATA, "23_hs5_kappa3_42_59.json"), encoding="utf-8"))
cmp23 = {}
for k, v in J23.get("results", {}).items():
    l = int(k)
    if l in res and "width" in v and l % 2 == 0 and v["width"] > 1e-6:
        rel = abs(res[l]["width"] - v["width"]) / max(v["width"], 1e-30)
        cmp23[l] = rel
        print(f"   [交叉核] ℓ={l}：精確寬 {res[l]['width']:.3e} vs 求積寬 {v['width']:.3e}"
              f"（相對差 {rel:.2%}）", flush=True)
ck("HS5-vs-求積", len(cmp23) >= 2 and all(cmp23[l] < 0.05 for l in cmp23),
   "偶 ℓ 且寬 > 1e−6（ℓ=42、46）：精確法 vs 求積法相對差 " +
   "／".join(f"{l}:{cmp23[l]:.2%}" for l in sorted(cmp23)) + " ⟹ 兩法一致；奇 ℓ 由 I₃≡0 定理排除比較")

# (5) 全 ℓ ≤ 58 之判別力總表
disc = {l: res[l]["width_over_sd"] for l in res if l % 2 == 0 and res[l]["m_formula"] >= 2}
ck("HS5-判別力保留", all(v < 1.0 for v in disc.values()),
   f"{len(disc)} 個偶 ℓ（維度 ≥2）之寬/sd < 1 ⟹ 高 ℓ 仍屬尖銳預言")


# (6) 並聯檢定力：GRF 全部落入模型區間之機率（單側零預言之組合顯著度）
import math as _m
_joint = 1.0
_ptab = {}
for l in sorted(res):
    if l % 2 or res[l]["m_formula"] < 2:
        continue
    h = res[l]["width"] / 2.0
    p = _m.erf(h / (res[l]["sd"] * _m.sqrt(2)))
    _ptab[l] = p
    _joint *= p
_z = _m.sqrt(-2 * _m.log(_joint)) if _joint > 0 else float("inf")
print(f"   並聯：P(GRF 全 11 個 ℓ 落入模型區間) = {_joint:.3e} ⟹ 排除 GRF 之顯著度 ≈ {_z:.2f}σ", flush=True)
ck("HS5-並聯檢定力", _joint < 1e-6,
   f"11 個偶 ℓ 之聯合零預言：GRF 通過機率 {_joint:.2e} ⟹ 檢定力 ≈ {_z:.2f}σ"
   f"（最強者 ℓ=46/58，其半寬 8.8e−7／8.0e−8 ≪ sd 0.0045／0.0040）")

npass = sum(1 for _, ok, _ in CHECKS if ok)
print(f"\n=== scripts/26：{npass} PASS ／ {len(CHECKS) - npass} FAIL ===")
out = {"basis_range": [LELL[0], LELL[-1]], "n_ell": len(LELL),
       "results": {str(k): v for k, v in res.items()},
       "cross_check_23": {str(k): v for k, v in cmp23.items()},
       "joint": {"p_grf_pass": _joint, "sigma": _z, "per_ell": {str(k): v for k, v in _ptab.items()}},
       "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in CHECKS],
       "n_pass": npass, "n_fail": len(CHECKS) - npass}
with open(os.path.join(DATA, "26_kappa3_to_58.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("EXIT = " + ("0" if npass == len(CHECKS) else "1"))
sys.exit(0 if npass == len(CHECKS) else 1)