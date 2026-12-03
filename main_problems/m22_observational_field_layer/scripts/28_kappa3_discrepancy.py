#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M22 scripts/28 — κ₃ 實作審計 ＋ 更正（回應 M17 04:38「不可重現」）
=====================================================================
**本檔係更正檔**：找出本 M scripts/16／23／25／26 之 κ₃ 實作缺陷，並重算全部高 ℓ 結果。

缺陷（根因）：上述四支把 **實基底係數 A** 直接餵入複 3j 收縮 Σ (ℓℓℓ|m₁m₂m₃) A A A。
  實基底（cos/sin）與複基底（Y_{ℓm}）之三線性核並不相同（相差逐場 √2 因子組合），
  ⟹ 該收縮 ≠ ∫f³/C_ℓ。診斷：對隨機實場 ℓ=30，像素積分與兩法之比
        pixel /(C_ℓ·Σ_實) = 0.5503（錯）
        pixel /(C_ℓ·Σ_複) = 1.000000001（對）
  而 scripts/13（R9 點預言）**用 real_to_complex** ⟹ 其 9 個點值正確（本檔 C2 逐值重現）。
  ⟹ 受影響者：χ_ℓ 區間（scripts/16／23／25／26）；不受影響者：點預言（scripts/13）與 GRF null（scripts/13）。

本檔：
  C1 像素仲裁（ℓ=30）：複係數版 = ∫f³，實基底版錯
  C2 點預言重現（ℓ=6..26）：複係數版逐值 = docs/08（9/9）
  C3 正確區間（ℓ=30..58）：實方向取樣 → 複係數 → κ₃
  C4 正確 null sd 與寬/sd
  C5 與 M17 實測對照（ℓ=30/42/58）
  C6 判詞：高 ℓ 區間不尖銳（寬/sd ≫ 1）⟹「9.454σ 零預言」**撤回**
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
TERMS_NPZ = os.path.join(DATA, "28_terms_cache.npz")
CHECKS = []


def ck(tag, cond, detail=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + " :: " + detail, flush=True)
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


from math import lgamma, fsum, exp as _exp


def w3f(l1, l2, l3, m1, m2, m3):
    """一般 3j（速度慢但已與 pixel 積分及 sympy 互核）；本檔一律以 (l,l,l) 呼叫"""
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


_TCACHE = {}


def terms(l):
    if l in _TCACHE:
        return _TCACHE[l]
    if os.path.exists(TERMS_NPZ):
        Z = np.load(TERMS_NPZ, allow_pickle=True)
        if f"l{l}" in Z:
            M, W = Z[f"l{l}"]
            _TCACHE[l] = list(zip(M[:, 0].tolist(), M[:, 1].tolist(), M[:, 2].tolist(), W.tolist()))
            return _TCACHE[l]
    out = []
    for m1 in range(-l, l + 1):
        for m2 in range(-l, l + 1):
            m3 = -m1 - m2
            if -l <= m3 <= l:
                w = w3f(l, l, l, m1, m2, m3)
                if abs(w) > 1e-14:
                    out.append((m1, m2, m3, w))
    _TCACHE[l] = out
    return out


def save_terms(ls):
    d = {}
    for l in ls:
        T = terms(l)
        M = np.array([[a, b, c] for a, b, c, _ in T], dtype=np.int32)
        W = np.array([w for *_, w in T], dtype=np.float64)
        d[f"l{l}"] = (M, W)
    np.savez_compressed(TERMS_NPZ, **d)


def kc(A, l, T):
    I3 = np.zeros(A.shape[0], dtype=complex)
    for m1, m2, m3, w in T:
        I3 += w * (A[:, l + m1] * A[:, l + m2] * A[:, l + m3])
    I1 = np.sum(np.abs(A) ** 2, axis=1)
    return (np.real(I3) if l % 2 == 0 else np.abs(I3)) / I1 ** 1.5


def kr_wrong(A, l, T):
    """缺陷版：實係數直接套複 3j（供對照，不再使用）"""
    I3 = np.zeros(A.shape[0])
    for m1, m2, m3, w in T:
        I3 += w * (A[:, l + m1] * A[:, l + m2] * A[:, l + m3])
    return I3 / np.sum(A ** 2, axis=1) ** 1.5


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


rng = np.random.default_rng(2026120321)

# ---------- C1 像素仲裁（ℓ=30）----------
print("=== C1 像素仲裁（ℓ=30，隨機實場）===", flush=True)
NG = 160
xq, wq = np.polynomial.legendre.leggauss(NG)
phq = 2 * np.pi * np.arange(NG) / NG
CT, PH = np.meshgrid(xq, phq, indexing="ij")
Wq = np.outer(wq, np.full(NG, 2 * np.pi / NG)).ravel()
ZF, PHI = CT.ravel(), PH.ravel()


def Y(l, m, ct, ph):
    am = abs(m)
    nn = np.sqrt((2 * l + 1) / (4 * np.pi) * np.exp(gammaln(l - am + 1) - gammaln(l + am + 1)))
    P = lpmv(am, l, ct)
    return nn * P if m == 0 else nn * np.sqrt(2) * P * (np.cos(am * ph) if m > 0 else np.sin(am * ph))


l0 = 30
T0 = terms(l0)
Ar = rng.normal(size=2 * l0 + 1)
Ar /= np.linalg.norm(Ar)
f = sum(Ar[l0 + m] * Y(l0, m, ZF, PHI) for m in range(-l0, l0 + 1))
pix = float(np.sum((f ** 3) * Wq))
Cl = float(np.sqrt((2 * l0 + 1) ** 3 / (4 * np.pi)) * w3f(l0, l0, l0, 0, 0, 0))
k_wrong = float(kr_wrong(Ar[None, :], l0, T0)[0])
k_right = float(kc(r2c(Ar[None, :], l0), l0, T0)[0])
pix_k = (pix / Cl)                      # I₁ = 1
print(f"   ∫f³ = {pix:+.9e}｜C_ℓ·κ(實3j) = {Cl*k_wrong:+.9e}｜C_ℓ·κ(複) = {Cl*k_right:+.9e}", flush=True)
ck("C1-複係數正確", abs(pix_k - k_right) / abs(k_right) < 1e-3,
   f"pixel/C_ℓ = {pix_k:+.6e} vs 複係數版 {k_right:+.6e}（相對差 "
   f"{abs(pix_k-k_right)/abs(k_right):.1e}）⟹ 複係數收縮 = ∫f³ 之正確核")
ck("C1-實基底錯誤", abs(pix_k - k_wrong) / max(abs(k_wrong), 1e-30) > 0.1,
   f"同一場：實基底版 {k_wrong:+.6e}，與 pixel 相差 "
   f"{abs(pix_k-k_wrong)/abs(pix_k):.1%} ⟹ scripts/16／23／25／26 之核錯")

# ---------- C2 點預言重現（ℓ=6..26）----------
print("\n=== C2 點預言重現（ℓ=6..26）===", flush=True)
J01 = json.load(open(os.path.join(DATA, "01_a5_invariants.json"), encoding="utf-8"))
DOC = {6: 0.169754, 10: 0.093968, 12: 0.099039, 16: -0.030804, 18: 0.069251,
       20: 0.047672, 22: 0.007839, 24: 0.051914, 26: 0.007698}
rec = {}
for l in DOC:
    A = np.array(J01["invariants"][str(l)]["coef"], dtype=float)
    A /= np.linalg.norm(A)
    T = terms(l)
    v_right = float(kc(r2c(A[None, :], l), l, T)[0])
    v_wrong = float(kr_wrong(A[None, :], l, T)[0])
    rec[l] = {"right": v_right, "wrong": v_wrong, "doc": DOC[l]}
    print(f"   ℓ={l:2d}：複係數 {v_right:+.6f}（文檔 {DOC[l]:+.6f}）｜實3j {v_wrong:+.6f}", flush=True)
ck("C2-點預言正確", all(abs(rec[l]["right"] - DOC[l]) < 5e-6 for l in DOC),
   "9/9 逐值重現 docs/08 之點預言 ⟹ **R9 之點值無誤**（scripts/13 用 real_to_complex）")
ck("C2-缺陷版近零", all(abs(rec[l]["wrong"]) < 5e-3 for l in DOC),
   "同一模型場，缺陷版（實基底套複 3j）給 ~0 ⟹ 高 ℓ 區間之所以「極窄」正因該缺陷")

# ---------- C3／C4 正確區間與 null sd ----------
print("\n=== C3／C4 正確區間（ℓ=30..58）＋ null sd ===", flush=True)
dB = np.load(M17_NPZ, allow_pickle=True)
rows = {}
print(f"{'ℓ':>3} {'實維':>3} {'正確 κ₃ 區間':>30} {'寬':>9} {'null sd':>9} {'寬/sd':>7}", flush=True)
for l in (30, 36, 40, 42, 46, 48, 50, 52, 54, 56, 58):
    T = terms(l)
    R = real_span(dB[str(l)].astype(complex), l)
    m = R.shape[0]
    U = rng.normal(size=(1500, m))
    U /= np.linalg.norm(U, axis=1, keepdims=True)
    k = kc(r2c(U @ R, l), l, T)
    A = (rng.normal(size=(8000, 2 * l + 1)) + 1j * rng.normal(size=(8000, 2 * l + 1))) / np.sqrt(2)
    for mm in range(1, l + 1):
        A[:, l - mm] = ((-1) ** mm) * np.conj(A[:, l + mm])
    kn = kc(A, l, T)
    sd = float(kn.std())
    rows[l] = {"dim": int(m), "min": float(k.min()), "max": float(k.max()),
               "width": float(k.max() - k.min()), "sd": sd,
               "ratio": float((k.max() - k.min()) / sd)}
    print(f"{l:3d} {m:3d} [{k.min():+.6f}, {k.max():+.6f}] {rows[l]['width']:9.6f} "
          f"{sd:9.5f} {rows[l]['ratio']:7.2f}", flush=True)
ck("C3-高ℓ不尖銳", all(rows[l]["ratio"] > 3 for l in rows),
   "全部 11 個 ℓ 之寬/sd > 3（最小 %.2f）⟹ 高 ℓ 之 κ₃ 區間**不尖銳**，"
   "與 M17 之 14–18× sd 同向" % min(rows[l]["ratio"] for l in rows))

# ---------- C5 與 M17 對照 ----------
M17 = {30: (7.155e-02, 4.028e-02), 42: (5.077e-02, 2.869e-02), 58: (3.774e-02, 2.044e-02)}
print("\n=== C5 與 M17 實測對照 ===", flush=True)
for l in (30, 42, 58):
    print(f"   ℓ={l}：本 M 寬 {rows[l]['width']:.4e} vs M17 寬 {M17[l][0]:.4e}"
          f"｜本 M 上界 {rows[l]['max']:+.4e} vs M17 {M17[l][1]:+.4e}", flush=True)
ck("C5-與M17同量級", all(abs(rows[l]["width"] - M17[l][0]) / M17[l][0] < 0.6 for l in (30, 42, 58)),
   "本 M 更正後之區間寬與 M17 實測同量級（差 < 60%）⟹ 分歧已定位為本 M 實作缺陷，非對方錯")

# ---------- C6 判詞 ----------
prod = 1.0
for l in rows:
    if l % 2:
        continue
    h = rows[l]["width"] / 2
    from math import erf, sqrt as _sqrt
    prod *= erf(h / (rows[l]["sd"] * _sqrt(2)))
ck("C6-撤回9.454σ", prod > 0.5,
   f"以正確核重算：P(GRF 落入 11 個 ℓ 之模型區間) = {prod:.3f} ⟹ 判別力 ≈ 0σ"
   "（原報 9.454σ 係缺陷核之產物）⟹ **撤回** docs/24 §3.4 與 docs/21 §七 之並聯檢定力")

npass = sum(1 for _, ok, _ in CHECKS if ok)
print(f"\n=== scripts/28：{npass} PASS ／ {len(CHECKS) - npass} FAIL ===")
out = {"root_cause": "實基底係數餵入複 3j 收縮（scripts/16/23/25/26）；scripts/13 用 real_to_complex 故正確",
       "C1": {"pixel_over_Cl": pix_k, "kc_complex": k_right, "kr_realbasis": k_wrong, "Cl": Cl},
       "C2": {str(k): v for k, v in rec.items()}, "C3": {str(k): v for k, v in rows.items()},
       "C5_M17": {str(k): v for k, v in M17.items()},
       "C6_p_grf_pass": prod,
       "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in CHECKS],
       "n_pass": npass, "n_fail": len(CHECKS) - npass}
with open(os.path.join(DATA, "28_kappa3_discrepancy.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("EXIT = " + ("0" if npass == len(CHECKS) else "1"))
sys.exit(0 if npass == len(CHECKS) else 1)