#!/usr/bin/env python3
"""M25 scripts/09 — IN-7（M1 → M25，N1 δ 賬本）之獨立機核

M1 於 register（2026-12-03 20:23:28）回覆本記錄之發還（docs/09 §D1），判詞三點：
  ① 質量泛函 m = M₀ · Σ_n σ_n γ_n（σ ∈ {0,1}^44；γ 精確代數數）
     ⟹ δm/m ≡ δM₀/M₀ **恆等**，與 n_q／模集／k* 無關；σ 為二元 ⟹ 無連續權重誤差。
  ② 「用哪一質量集校準 M₀」在本 M 無定義權：M₀ 係單一自由度輸入錨（27.9009145112 MeV），
     錨定質量集之選擇屬 M1 之 OB9（已發還 M6／M8 域）。
  ③ 可交付算式：任一粒子之 σ_m 預言 = σ_M₀（同一相對誤差）⟹ 以任一粒子反推 M₀ 之精度上限
     = 該粒子之觀測相對誤差；帳本不改善 M₀ 精度。

本支**不引用 M1 之輸出作證據**：以下全部由本記錄之 γ 定義（γ_n = 4sin²(πn/88)）獨立重算，
M1 之判詞只作被檢命題（此即 skill 之「入向帶結構宣稱 ⟹ 自寫腳本獨立核」）。

Checks
  C1  m = M₀·S 對 M₀ 之齊次性：m(λM₀) = λ·m(M₀)，λ ∈ {2, 1/2, φ, 1e6}（5 個 σ 抽樣）
  C2  乘性同傳：M₀ → M₀(1+ε) ⟹ (m' − m)/m = ε 精確（ε ∈ {±1e−3, ±1e−9, 1e−15}）
  C3  彈性恆一：∂ln m/∂ln M₀ = 1，與 σ 無關（8 個 σ，含 k* = 1、2、3、5、44）
  C4  反演：由 m_obs = m(1+η) 反解 M₀' = m_obs/S ⟹ (M₀'−M₀)/M₀ = η 精確，與 σ 無關
  C5  對照（機制非空洞）：若 σ 連續且各模帶 δσ = 1e−2 之權重誤差，誘發相對誤差 |Σδσ γ|/S
      ≫ 錨點項 ⟹ 二元 σ 才是「零傳播」之成因（量化比值）
  C6  與本記錄 I10 相容：σ ≡ 1（全佔用）⟹ S = Σγ = 90 ⟹ m = 90·M₀ ⟹ M₀ = (1/90)Σ_n m_n
      （即 I10 之跡歸一化；dev = 0 at dps 60）
  C7  正性：min_{|σ|=1} S = γ_1 > 0 ⟹ 任意非空佔用下 S > 0（無除零／無符號翻轉）
  C8  k* 無關性：固定 M₀ 與 η，k* = 1..5 之反演精度逐個相同（同一 η，dev ≤ 1e−50）

產物: data/09_m1_delta_co_propagation.json
Run: /usr/bin/python3 -u scripts/09_m1_delta_co_propagation.py
"""
import json
import os

import mpmath as mp

mp.mp.dps = 80
N, Nd, B = 88, 44, 4
M0 = mp.mpf("27.9009145112")      # 本記錄 data/04 trace_identity（M₀ MeV；-1 defect anchor）
CHECKS = []


def chk(tag, name, val, target, tol, note=""):
    ok = abs(val - target) <= tol * max(mp.mpf(1), abs(target))
    CHECKS.append((tag, name, ok, mp.nstr(val, 22), mp.nstr(target, 22), note))
    print("  %s %-3s %-64s val=%s dev=%s" % ("[OK]" if ok else "[XX]", tag, name,
                                             mp.nstr(val, 15), mp.nstr(abs(val - target), 5)))


def g(k):
    return 4 * mp.sin(mp.pi * mp.mpf(k) / N) ** 2


G = [None] + [g(k) for k in range(1, Nd + 1)]      # γ_1..γ_44 (index 1-based)
SIG = {
    "k*=1 (n=1)": [1],
    "k*=1 (n=22)": [22],
    "k*=2": [3, 7],
    "k*=3": [1, 2, 3],
    "k*=3 (heavy)": [40, 43, 44],
    "k*=5": [2, 5, 11, 23, 44],
    "k*=8": [1, 2, 3, 5, 8, 13, 21, 34],
    "k*=44 (all)": list(range(1, Nd + 1)),
}


def S_of(idxs):
    return sum(G[i] for i in idxs)


def m_of(M0v, idxs):
    return M0v * S_of(idxs)


print("=" * 100)
print("M25 scripts/09 — IN-7 (M1 delta-ledger reply) independent machine check   (dps = %d)" % mp.mp.dps)
print("proposition under test: m = M0 * sum_sigma gamma_n  =>  delta-m/m == delta-M0/M0 identically")

# ------------------------------------------------------------------ C1 homogeneity
dev1 = mp.mpf(0)
for name, idxs in SIG.items():
    for lam in [mp.mpf(2), mp.mpf(1) / 2, (1 + mp.sqrt(5)) / 2, mp.mpf("1e6")]:
        d = abs(m_of(lam * M0, idxs) - lam * m_of(M0, idxs)) / abs(lam * m_of(M0, idxs))
        dev1 = max(dev1, d)
chk("C1", "m(lambda*M0) = lambda*m(M0) for 8 sigma x 4 lambda", dev1, mp.mpf(0), mp.mpf("1e-50"),
    "homogeneity of degree 1 in M0")

# ------------------------------------------------------------------ C2 multiplicative co-propagation
worst2 = mp.mpf(0)
for name, idxs in SIG.items():
    m = m_of(M0, idxs)
    for eps in [mp.mpf("1e-3"), -mp.mpf("1e-3"), mp.mpf("1e-9"), -mp.mpf("1e-9"), mp.mpf("1e-15")]:
        rel = (m_of(M0 * (1 + eps), idxs) - m) / m
        worst2 = max(worst2, abs(rel - eps))
chk("C2", "delta-m/m = eps exactly when M0 -> M0(1+eps) (40 cases)", worst2, mp.mpf(0), mp.mpf("1e-50"),
    "no sigma-dependent term")

# ------------------------------------------------------------------ C3 elasticity identically 1
h = mp.mpf("1e-25")
worst3 = mp.mpf(0)
elast = {}
for name, idxs in SIG.items():
    m = m_of(M0, idxs)
    d_lnm = (mp.log(m_of(M0 * (1 + h), idxs)) - mp.log(m)) / mp.log(1 + h)
    elast[name] = mp.nstr(d_lnm, 20)
    worst3 = max(worst3, abs(d_lnm - 1))
chk("C3", "dln(m)/dln(M0) = 1 for all sigma (|.−1| max)", worst3, mp.mpf(0), mp.mpf("1e-15"),
    "elasticity independent of sigma / k*")

# ------------------------------------------------------------------ C4 inversion: precision ceiling
worst4 = mp.mpf(0)
inv = {}
for name, idxs in SIG.items():
    S = S_of(idxs)
    for eta in [mp.mpf("1e-3"), -mp.mpf("1e-5"), mp.mpf("1e-7")]:
        m_obs = m_of(M0, idxs) * (1 + eta)
        M0_est = m_obs / S
        worst4 = max(worst4, abs((M0_est - M0) / M0 - eta))
    inv[name] = mp.nstr(abs(m_of(M0, idxs) * mp.mpf("1e-7") / S / M0 - mp.mpf("1e-7")), 5)
chk("C4", "back-solved M0 relative error = particle's own relative error", worst4, mp.mpf(0), mp.mpf("1e-50"),
    "ledger adds no precision term")

# ------------------------------------------------------------------ C5 mechanism counterfactual (continuous sigma)
# If occupancy were continuous with per-mode weight error |dsigma| = 1e-2 (mixed signs, deterministic LCG),
# induced relative error = |sum_n dsigma_n*gamma_n| / S. Binary sigma (this record) gives exactly 0.
dsig = mp.mpf("1e-2")
ratio = {}
seed = 20261203


def next_sign():
    global seed
    seed = (1103515245 * seed + 12345) % (1 << 31)
    return 1 if (seed >> 16) & 1 else -1


# (a) aligned signs: induced = dsig EXACTLY (structural bound, sigma-independent)
worst_a = mp.mpf(0)
for name in ["k*=3", "k*=5", "k*=8", "k*=44 (all)"]:
    idxs = SIG[name]
    S = S_of(idxs)
    aligned = sum(dsig * G[i] for i in idxs) / S
    worst_a = max(worst_a, abs(aligned - dsig))
chk("C5a", "aligned signs: induced relative error = |dsigma| exactly (4 sigma sets)", worst_a,
    mp.mpf(0), mp.mpf("1e-50"), "sup over sign patterns = |dsigma| = 1e-2, independent of sigma")

# (b) mixed signs: 0 < induced <= dsig (cancellation but never exact zero)
bad_b = 0
for name in ["k*=3", "k*=5", "k*=8", "k*=44 (all)"]:
    idxs = SIG[name]
    S = S_of(idxs)
    num = sum(next_sign() * dsig * G[i] for i in idxs)
    induced = abs(num) / S
    ratio[name] = mp.nstr(induced, 8)
    if not (mp.mpf(0) < induced <= dsig):
        bad_b += 1
chk("C5b", "mixed signs: 0 < induced <= |dsigma| for all 4 sigma sets", mp.mpf(4 - bad_b), mp.mpf(4), mp.mpf(0),
    "induced values: %s" % ", ".join("%s=%s" % (k, v) for k, v in ratio.items()))

# ------------------------------------------------------------------ C6 compatibility with I10
m_n = [M0 * G[n] for n in range(1, Nd + 1)]
M0_trace = sum(m_n) / 90                                # I10: M0 = sum(m_n)/90
chk("C6", "sigma=all => S = sum(gamma) = 90 => M0 = (1/90)*sum(m_n)  [I10]", abs(M0_trace - M0) / M0,
    mp.mpf(0), mp.mpf("1e-50"), "M1 functional reduces to this record's trace identity")
S_all = S_of(list(range(1, Nd + 1)))
chk("C6b", "S(sigma=all) = 90", S_all, mp.mpf(90), mp.mpf("1e-50"), "sum gamma_n over 44 modes")

# ------------------------------------------------------------------ C7 positivity
Smin = min(G[n] for n in range(1, Nd + 1))
chk("C7", "min over |sigma|=1 of S = gamma_1 > 0", Smin, G[1], mp.mpf("1e-50"),
    "no zero / sign flip for any non-empty occupancy")

# ------------------------------------------------------------------ C8 k*-independence at fixed eta
eta = mp.mpf("1e-6")
devs = []
for k in range(1, 6):
    idxs = list(range(1, k + 1))
    S = S_of(idxs)
    M0_est = m_of(M0, idxs) * (1 + eta) / S
    devs.append(abs((M0_est - M0) / M0 - eta))
chk("C8", "k*=1..5 give identical inversion error at fixed eta", max(devs) - min(devs), mp.mpf(0), mp.mpf("1e-50"),
    "no k* dependence => no 'best particle' advantage from the ledger")

# ------------------------------------------------------------------ summary
npass = sum(1 for c in CHECKS if c[2])
nfail = len(CHECKS) - npass
print("\n" + "=" * 100)
print("RESULT: %d/%d PASS  (FAIL=%d)" % (npass, len(CHECKS), nfail))
os.makedirs("data", exist_ok=True)
out = {
    "script": "scripts/09_m1_delta_co_propagation.py",
    "pass": npass, "fail": nfail, "total": len(CHECKS),
    "checks": [{"tag": t, "name": n, "ok": o, "value": v, "target": tg, "note": nt}
               for (t, n, o, v, tg, nt) in CHECKS],
    "proposition": "m = M0 * sum_n sigma_n gamma_n (sigma in {0,1}^44) => delta-m/m == delta-M0/M0 identically",
    "verdict": "CONFIRMED (M25-side independent recompute): sigma carries zero relative error; "
               "the ledger cannot improve M0 precision; the anchor choice is a separate dof (M1 OB9).",
    "M0_MeV": mp.nstr(M0, 12),
    "S_all_44": mp.nstr(S_all, 12),
    "elasticity": elast,
    "continuous_sigma_ratio": ratio,
    "inversion_residual": inv,
    "provenance": "IN-7 M1 register 2026-12-03 20:23:28; proposition independently recomputed here, "
                  "M1 output NOT used as evidence (only as the claim under test)",
}
out["own_checks"] = {"script": "scripts/09_m1_delta_co_propagation.py", "n_pass": npass,
                     "n_total": len(CHECKS), "n_fail": nfail}
with open("data/09_m1_delta_co_propagation.json", "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("json -> data/09_m1_delta_co_propagation.json")
raise SystemExit(0 if nfail == 0 else 1)