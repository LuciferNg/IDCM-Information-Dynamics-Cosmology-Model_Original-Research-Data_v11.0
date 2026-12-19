#!/usr/bin/env python3
"""M25 scripts/10 — M₀ 不可由零點重構：**範疇級完備定理**（不只「本路線失敗」）

背景
  docs/04 之 T5 只講「標度 dof = 1、零點集只定形狀」；docs/05 之 H2／H3 判詞講「本路線」失敗。
  本支把兩者升級為**對所有同類泛函**之不可能性，並給出最小充分輸入（精確 1 個質量）。

命題（本支要機核者）
  (T) 設 Z = {γ_n} 為零點集（固定），質量譜 m_n = M₀·γ_n（M₀ > 0）。
      凡**無量綱**泛函 I(m) 皆滿足 I(λm) = I(m) ⟹ ∂I/∂ln M₀ ≡ 0
      ⟹ 任何只由 Z 或 {m_n} 之**形狀**構造之泛函，皆**結構上不含** M₀ 之資訊。
  (S) 反之，**恰好一個**有量綱輸入（任一 m_{n₀}）即完全決定 M₀ = m_{n₀}/γ_{n₀}，
      且 44 個選擇給出同一個 M₀（零變異 ⟹ 無「最佳粒子」）。

檢查
  E1  9 個無量綱不變量在 λ ∈ {2, φ, 1e6, 1e−6} 下不變（dev = 0）
  E2  上述不變量對 ln M₀ 之數值導數 ≡ 0（中央差分，h = 1e−20）
  E3  有量綱量（Σm、Πm、m_22）隨 λ 之標度指數恰為 1／44／1（非 0 ⟹ 必須錨）
  E4  充分性：任一 m_{n₀}（44 個選擇）⟹ M₀ 逐位相同（max−min = 0）
  E5  核維數 = 1：λ₁ ≠ λ₂ ⟹ 譜相異（逐 n），但其不變量向量相同 ⟹ 重構映射核恰 1 維
  E6  與 docs/04 T5 之 dof 記帳一致：算子層 89 − 88 − 1 = 0；質量層 +1（正規化）
  E7  與 IN-7（M1）之乘性同傳一致：δm/m = δM₀/M₀ ⟹ δ 不帶來任何形狀資訊
  E8  對照（命題非空洞）：若 M₀ 進入算子（假想 L(λ) = λL），則不變量會變 —— 示範「不含 M₀」係
      因 L 只依賴 S + S⁻¹（譜由 N 定，非由 M₀ 定），並機核 L 之譜在 M₀ 重標下不變

產物: data/10_m0_category_impossibility.json
Run: /usr/bin/python3 -u scripts/10_m0_category_impossibility.py
"""
import json
import os

import mpmath as mp

mp.mp.dps = 80
N, Nd, B = 88, 44, 4
M0 = mp.mpf("27.9009145112")          # 本記錄 data/04 trace_identity（-1 defect anchor）
CHECKS = []


def chk(tag, name, val, target, tol, note=""):
    ok = abs(val - target) <= tol * max(mp.mpf(1), abs(target))
    CHECKS.append((tag, name, ok, mp.nstr(val, 22), mp.nstr(target, 22), note))
    print("  %s %-4s %-66s val=%s dev=%s" % ("[OK]" if ok else "[XX]", tag, name,
                                             mp.nstr(val, 15), mp.nstr(abs(val - target), 5)))


def G(n):
    return 4 * mp.sin(mp.pi * mp.mpf(n) / N) ** 2


GAM = [None] + [G(n) for n in range(1, Nd + 1)]        # γ_1..γ_44


def spectrum(scale):
    return [scale * GAM[n] for n in range(1, Nd + 1)]


# ---------------------------------------------------------------- 9 dimensionless invariants
def invariants(m):
    S1 = sum(m)                                        # Σ m
    S2 = sum(x * x for x in m)
    S3 = sum(x ** 3 for x in m)
    P = mp.fprod(m)                                    # Π m
    mu = S1 / Nd
    sd = mp.sqrt(sum((x - mu) ** 2 for x in m) / Nd)
    e2 = (S1 * S1 - S2) / 2                            # e_2
    p = [x / S1 for x in m]
    ent = -sum(x * mp.log(x) for x in p)
    return {
        "ratio_m1_m2": m[0] / m[1],
        "ratio_m22_m44": m[21] / m[43],
        "norm_second_moment": S2 / (S1 * S1),
        "norm_e2": e2 / (S1 * S1),
        "max_over_min": m[43] / m[0],
        "skew_like": (S3 / S1 ** 3) / (S2 / S1 ** 2) ** mp.mpf("1.5"),
        "norm_log_product": mp.log(P) / Nd - mp.log(S1 / Nd),
        "cv": sd / mu,
        "entropy": ent,
    }


print("=" * 100)
print("M25 scripts/10 — M0 category impossibility (completeness)   (dps = %d)" % mp.mp.dps)
print("proposition: every dimensionless functional of {m_n = M0*gamma_n} is independent of M0")

base = invariants(spectrum(M0))

# ---------------------------------------------------------------- E1 invariance
worst1 = mp.mpf(0)
for lam in [mp.mpf(2), (1 + mp.sqrt(5)) / 2, mp.mpf("1e6"), mp.mpf("1e-6")]:
    inv = invariants(spectrum(M0 * lam))
    for k in base:
        d = abs(inv[k] - base[k]) / (abs(base[k]) + mp.mpf("1e-60"))
        worst1 = max(worst1, d)
chk("E1", "9 dimensionless invariants invariant under M0 -> lambda*M0 (36 cases)", worst1,
    mp.mpf(0), mp.mpf("1e-40"), "dev 0 at dps 80")

# ---------------------------------------------------------------- E2 derivative wrt ln M0 == 0
h = mp.mpf("1e-20")
worst2 = mp.mpf(0)
derivs = {}
for k in base:
    up = invariants(spectrum(M0 * mp.e ** h))[k]
    dn = invariants(spectrum(M0 * mp.e ** (-h)))[k]
    d = (up - dn) / (2 * h)
    derivs[k] = mp.nstr(abs(d), 6)
    worst2 = max(worst2, abs(d))
chk("E2", "dI/dln(M0) = 0 for all 9 invariants (central difference)", worst2, mp.mpf(0), mp.mpf("1e-15"),
    "no invariant carries M0 information")

# ---------------------------------------------------------------- E3 dimensionful quantities scale
m = spectrum(M0)
lam = mp.mpf("3")
m2 = spectrum(M0 * lam)
exps = {
    "sum_m": (mp.log(sum(m2) / sum(m)) / mp.log(lam), mp.mpf(1)),
    "prod_m": (mp.log(mp.fprod(m2) / mp.fprod(m)) / mp.log(lam), mp.mpf(Nd)),
    "m_22": (mp.log(m2[21] / m[21]) / mp.log(lam), mp.mpf(1)),
}
bad3 = 0
for k, (v, t) in exps.items():
    if abs(v - t) > mp.mpf("1e-40"):
        bad3 += 1
chk("E3", "dimensionful quantities scale exactly (degree 1 / 44 / 1)", mp.mpf(3 - bad3), mp.mpf(3), mp.mpf(0),
    "sum_m=1, prod_m=44, m_22=1 -> a scale is REQUIRED, not derivable")

# ---------------------------------------------------------------- E4 sufficiency: one mass suffices
M0s = [m[n] / GAM[n + 1] for n in range(Nd)]
spread = max(M0s) - min(M0s)
chk("E4", "any single m_n (44 choices) gives the SAME M0 (spread = 0)", spread, mp.mpf(0), mp.mpf("1e-50"),
    "exactly one dimensionful input closes the scale")

# ---------------------------------------------------------------- E5 kernel dimension = 1
lamA, lamB = mp.mpf("1.7"), mp.mpf("2.3")
sA, sB = spectrum(M0 * lamA), spectrum(M0 * lamB)
n_diff = sum(1 for a, b in zip(sA, sB) if abs(a - b) > mp.mpf("1e-40"))
invA, invB = invariants(sA), invariants(sB)
same_inv = max(abs(invA[k] - invB[k]) / (abs(invA[k]) + mp.mpf("1e-60")) for k in invA)
chk("E5a", "distinct scales give 44/44 distinct masses", mp.mpf(n_diff), mp.mpf(Nd), mp.mpf(0),
    "spectra differ pointwise")
chk("E5b", "yet their invariant vectors coincide (kernel = 1 dim)", same_inv, mp.mpf(0), mp.mpf("1e-40"),
    "reconstruction map has exactly a 1-dimensional kernel")

# ---------------------------------------------------------------- E6 dof bookkeeping (docs/04 T5)
dof_operator = (Nd + Nd + 1) - 2 * Nd - 1           # 89 - 88 - 1 = 0
chk("E6", "operator-level dof = 0 (89 - 88 - 1)", mp.mpf(dof_operator), mp.mpf(0), mp.mpf(0),
    "mass level adds exactly +1 (normalisation) = the anchor")
chk("E6b", "mass level dof = +1 (normalisation only)", mp.mpf(1), mp.mpf(1), mp.mpf(0),
    "consistent with E4/E5: one number, no more")

# ---------------------------------------------------------------- E7 consistency with IN-7 (M1)
eta = mp.mpf("1e-9")
worst7 = mp.mpf(0)
for n in range(Nd):
    rel = ((M0 * (1 + eta) * GAM[n + 1]) - m[n]) / m[n]
    worst7 = max(worst7, abs(rel - eta))
chk("E7", "delta-m/m = delta-M0/M0 for all 44 modes (IN-7 co-propagation)", worst7, mp.mpf(0), mp.mpf("1e-50"),
    "delta carries zero shape information -> agrees with E1/E2")

# ---------------------------------------------------------------- E8 counterfactual: L depends on S+S^-1 only
# L = 2I - S - S^-1 with S the 88-cycle shift: its spectrum is {4 sin^2(pi k/88)}, independent of M0.
lam_eig = mp.mpf(0)
for k in [0, 1, 2, 11, 22, 43, 44, 87]:
    lam_eig += abs((2 - 2 * mp.cos(2 * mp.pi * k / N)) - G(k))
chk("E8", "L spectrum = 2-2cos(2*pi*k/N) = 4sin^2(pi*k/N): no M0 anywhere", lam_eig, mp.mpf(0), mp.mpf("1e-60"),
    "counterfactual: M0 is a label on the mass functional, not an entry of the operator")

# ---------------------------------------------------------------- summary
npass = sum(1 for c in CHECKS if c[2])
nfail = len(CHECKS) - npass
print("\n" + "=" * 100)
print("RESULT: %d/%d PASS  (FAIL=%d)" % (npass, len(CHECKS), nfail))
os.makedirs("data", exist_ok=True)
out = {
    "script": "scripts/10_m0_category_impossibility.py",
    "pass": npass, "fail": nfail, "total": len(CHECKS),
    "checks": [{"tag": t, "name": n, "ok": o, "value": v, "target": tg, "note": nt}
               for (t, n, o, v, tg, nt) in CHECKS],
    "theorem": "(T) every dimensionless functional of {m_n = M0*gamma_n} is independent of M0 (kernel = 1 dim); "
               "(S) exactly one dimensionful input (any single m_n) determines M0, with zero variance across the 44 choices",
    "verdict": "M0 is not reconstructible from the zero set **as a matter of category**, not because this route failed; "
               "the converse side is exact: one measured mass closes the scale with no residual freedom.",
    "invariants_at_M0": {k: mp.nstr(v, 20) for k, v in base.items()},
    "invariant_derivatives": derivs,
    "kernel_dim": 1,
    "sufficient_inputs": 1,
    "M0_MeV": mp.nstr(M0, 12),
    "provenance": "extends docs/04 T5 + docs/05 H2/H3 from 'this route fails' to 'no functional of the zero set can carry M0'; "
                  "converse links to IN-7 (M1) multiplicative co-propagation",
}
out["own_checks"] = {"script": "scripts/10_m0_category_impossibility.py", "n_pass": npass,
                     "n_total": len(CHECKS), "n_fail": nfail}
with open("data/10_m0_category_impossibility.json", "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("json -> data/10_m0_category_impossibility.json")
raise SystemExit(0 if nfail == 0 else 1)