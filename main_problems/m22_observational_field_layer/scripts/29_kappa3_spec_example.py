#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M22 scripts/29 — κ₃ 規範定義 ＋ 可對數工作示例（供 M17 逐位核）
=================================================================
本檔係「規格書」性質：定義、m 三元組規則、一個固定輸入之完整算例（ℓ=42），
並以像素積分獨立驗算（⟹ 示例本身可被第三方以任何方法核對）。

定義（偶 ℓ）：
    a = Ψ(A)  ：實基底係數 A（序 m = −ℓ..ℓ，cos/sin）→ 複係數
                a_ℓ = A_ℓ ；a_{ℓ+m} = (A_{ℓ+m} − i·A_{ℓ−m})/√2 ；a_{ℓ−m} = (−1)^m conj(a_{ℓ+m})
    I₁ = Σ_m |a_m|²
    I₃ = Σ_{m₁+m₂+m₃=0, |m_i|≤ℓ} (ℓ ℓ ℓ | m₁ m₂ m₃) a_{m₁} a_{m₂} a_{m₃}
    κ₃ = Re I₃ / I₁^{3/2}   （偶 ℓ；奇 ℓ 用 |I₃|，且本 M 之宇稱定理 ⟹ 模型奇 ℓ κ₃ ≡ 0）
等價（無 3j）：
    κ₃ = ∫ f_ℓ³ dΩ / ( C_ℓ · I₁^{3/2} ) ，C_ℓ = √((2ℓ+1)³/4π)·(ℓℓℓ|000)
"""
import json
import os
import sys

import numpy as np
from scipy.special import gammaln, lpmv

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


from math import lgamma, fsum, exp as _exp


def w3f(l1, l2, l3, m1, m2, m3):
    if abs(m1) > l1 or abs(m2) > l2 or abs(m3) > l3 or m1 + m2 + m3 != 0:
        return 0.0
    if l3 < abs(l1 - l2) or l3 > l1 + l2:
        return 0.0

    def lg(n):
        return lgamma(n + 1.0) if n >= 0 else float("inf")
    pre = 0.5 * (lg(l1 + l2 - l3) + lg(l1 - l2 + l3) + lg(-l1 + l2 + l3) - lg(l1 + l2 + l3 + 1)
                 + lg(l1 + m1) + lg(l1 - m1) + lg(l2 + m2) + lg(l2 - m2) + lg(l3 + m3) + lg(l3 - m3))
    if pre == float("inf"):
        return 0.0
    zmin = max(0, l2 - l3 - m1, l1 - l3 + m2)
    zmax = min(l1 + l2 - l3, l1 - m1, l2 + m2)
    if zmax < zmin:
        return 0.0
    v = fsum(((-1.0) ** z) * _exp(-(lg(z) + lg(l1 + l2 - l3 - z) + lg(l1 - m1 - z) + lg(l2 + m2 - z)
                                     + lg(l3 - l2 + m1 + z) + lg(l3 - l1 - m2 + z)))
             for z in range(zmin, zmax + 1)) * _exp(pre)
    if (l1 - l2 - m3) % 2 != 0:
        v = -v
    return v


def terms(l):
    out = []
    for m1 in range(-l, l + 1):
        for m2 in range(-l, l + 1):
            m3 = -m1 - m2
            if -l <= m3 <= l:
                w = w3f(l, l, l, m1, m2, m3)
                if abs(w) > 1e-14:
                    out.append((m1, m2, m3, w))
    return out


def r2c(A, l):
    a = np.zeros(2 * l + 1, dtype=complex)
    a[l] = A[l]
    for m in range(1, l + 1):
        am = (A[l + m] - 1j * A[l - m]) / np.sqrt(2)
        a[l + m] = am
        a[l - m] = ((-1) ** m) * np.conj(am)
    return a


def c2r(a, l):
    c = np.zeros(2 * l + 1)
    c[l] = float(np.real(a[l]))
    for m in range(1, l + 1):
        c[l + m] = np.sqrt(2) * float(np.real(a[l + m]))
        c[l - m] = -np.sqrt(2) * float(np.imag(a[l + m]))
    return c


# ---------- 算例：ℓ = 42，u = (0.6, 0.8) ----------
l = 42
dB = np.load(M17_NPZ, allow_pickle=True)
Qc = dB[str(l)].astype(complex)
M = np.array([c2r(v, l) for v in Qc]).T
q, r = np.linalg.qr(M)
keep = [i for i in range(q.shape[1]) if abs(r[i, i]) > 1e-9 * max(1.0, np.abs(r).max())]
R = q[:, keep].T                     # (2, 85) 實基底正交歸一基
u = np.array([0.6, 0.8])
A = u @ R
a = r2c(A, l)
T = terms(l)
I1 = float(np.sum(np.abs(a) ** 2))
I3 = complex(sum(w * a[l + m1] * a[l + m2] * a[l + m3] for m1, m2, m3, w in T))
k3 = float(np.real(I3) / I1 ** 1.5)
Cl = float(np.sqrt((2 * l + 1) ** 3 / (4 * np.pi)) * w3f(l, l, l, 0, 0, 0))

print("=== κ₃ 工作示例（ℓ=42，隨機種子固定 u）===", flush=True)
print(f"   u = {u.tolist()}（實係數，於實基底正交歸一基上）｜Σu² = {float(np.sum(u**2)):.6f}", flush=True)
print(f"   A_m（m = 0,1,2,3,4）: {[round(float(A[l+m]), 12) for m in range(5)]}", flush=True)
print(f"   a_m（m = 0..4）: {[(round(float(np.real(a[l+m])),10), round(float(np.imag(a[l+m])),10)) for m in range(5)]}", flush=True)
print(f"   I₁ = {I1:.12f}", flush=True)
print(f"   I₃ = {I3.real:+.12e} {I3.imag:+.2e}i（虛部應 ~0）", flush=True)
print(f"   κ₃ = {k3:+.12e}", flush=True)
print(f"   C_ℓ = {Cl:.12f}", flush=True)

# ---------- 像素獨立驗算 ----------
NG = 200
xq, wq = np.polynomial.legendre.leggauss(NG)
phq = 2 * np.pi * np.arange(NG) / NG
CT, PH = np.meshgrid(xq, phq, indexing="ij")
Wq = np.outer(wq, np.full(NG, 2 * np.pi / NG)).ravel()
ZF, PHI = CT.ravel(), PH.ravel()


def Y(ll, m, ct, ph):
    am = abs(m)
    nn = np.sqrt((2 * ll + 1) / (4 * np.pi) * np.exp(gammaln(ll - am + 1) - gammaln(ll + am + 1)))
    P = lpmv(am, ll, ct)
    return nn * P if m == 0 else nn * np.sqrt(2) * P * (np.cos(am * ph) if m > 0 else np.sin(am * ph))


f = sum(A[l + m] * Y(l, m, ZF, PHI) for m in range(-l, l + 1))
pix = float(np.sum((f ** 3) * Wq))
k3_pix = (pix / Cl) / I1 ** 1.5
print(f"   ∫f³ = {pix:+.12e} ⟹ κ₃（像素路徑）= {k3_pix:+.12e}", flush=True)
ck("E1-兩路一致", abs(k3_pix - k3) / abs(k3) < 1e-6,
   f"κ₃（3j）= {k3:+.9e} vs κ₃（像素）= {k3_pix:+.9e} ⟹ 相對差 {abs(k3_pix-k3)/abs(k3):.1e}")
ck("E2-I₃實數", abs(I3.imag) < 1e-9 * max(1.0, abs(I3.real)),
   f"Im I₃ = {I3.imag:+.2e}（實場 ⟹ 應 ~0）")
ck("E3-三元組規則", all(m1 + m2 + m3 == 0 and max(abs(m1), abs(m2), abs(m3)) <= l
                     for m1, m2, m3, _ in T),
   f"m 三元組：m₁+m₂+m₃ = 0、|m_i| ≤ ℓ、|3j| > 1e−14 ⟹ 非零項 = {len(T)}（ℓ=42）")

npass = sum(1 for _, ok, _ in CHECKS if ok)
print(f"\n=== scripts/29：{npass} PASS ／ {len(CHECKS) - npass} FAIL ===")
out = {"definition": "κ₃ = Re I₃ / I₁^{3/2}, I₃ = Σ_{m1+m2+m3=0} (ℓℓℓ|m1m2m3) a a a, a = Ψ(A)",
       "triple_rule": "m1+m2+m3=0, |mi|<=l, |3j|>1e-14",
       "example": {"ell": l, "u": u.tolist(), "A_0_to_4": [float(A[l + m]) for m in range(5)],
                   "a_0_to_4": [[float(np.real(a[l + m])), float(np.imag(a[l + m]))] for m in range(5)],
                   "I1": I1, "I3_real": I3.real, "I3_imag": I3.imag, "kappa3": k3,
                   "kappa3_pixel": k3_pix, "C_ell": Cl, "n_terms": len(T)},
       "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in CHECKS],
       "n_pass": npass, "n_fail": len(CHECKS) - npass}
with open(os.path.join(DATA, "29_kappa3_spec_example.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("EXIT = " + ("0" if npass == len(CHECKS) else "1"))
sys.exit(0 if npass == len(CHECKS) else 1)