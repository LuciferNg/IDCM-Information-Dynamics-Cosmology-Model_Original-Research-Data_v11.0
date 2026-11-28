#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/01 — T1 承載力 ＋ gate② 格點歸屬（乘積譜 Λ_{n,m} = γ_n·μ_m）

判準見 docs/01 §二／§四（凍結）：
  格點 = { log(γ_b/γ_a) + Δ·logφ : a<b ∈ 1..44, Δ ∈ [−33,33] }   （946×67 = 63,382 點）
  best(R)  = min |log R − lattice|
  ε 階梯 = {1e−6, 1e−4, 1e−3, 1e−2}
  null    = 隨機目標 log-uniform 落 [ln m_e, ln m_t]，量 P(單目標命中 ≤ ε)   （10⁷ draws）
  判據    = 只有 P ≤ 1e−7 之 ε 可作證據

附帶（純代數，structural）：
  ceiling：若 R > span_chain = γ₄₄/γ₁ ⟹ Δℓ = 0 結構上不可能 ⟹ 必須 |Δℓ| ≥ 1
  distinct λ、log 最近鄰間距分佈、排序池自檢（200 暴力對照，skill §4b‴）

執行：/usr/bin/python3 scripts/01_capacity_and_lattice.py
輸出：data/01_capacity_lattice.json
"""
import json
import os
import sys

import mpmath as mp
import numpy as np

mp.mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

NRING, ND, KLEVEL = 88, 44, 34
EPS_LIST = [1e-6, 1e-4, 1e-3, 1e-2]
NMC = 10_000_000
SEED = 261128


def gamma_mp(n):
    return 4 * mp.sin(mp.pi * n / NRING) ** 2


PHI = (1 + mp.sqrt(5)) / 2
LOGPHI = mp.log(PHI)

# ---------- 觀測質量（PDG 2024，M14 data/mrB_phys_inputs.json 為權威來源） ----------
MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
RATIOS = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"),
          ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]

print("=" * 90)
print("M26 scripts/01 — T1 承載力 + gate② 格點歸屬（乘積譜）")
print("=" * 90)

# ---------- T1 承載力 ----------
g1 = gamma_mp(1)
g44 = gamma_mp(44)
span_chain = g44 / g1
span_tree = PHI ** 33
span_prod = span_chain * span_tree
print("\n[T1] 承載力（純代數）")
print(f"  γ₁ = {mp.nstr(g1, 18)}｜γ₄₄ = {mp.nstr(g44, 18)}")
print(f"  span_chain = γ₄₄/γ₁            = {mp.nstr(span_chain, 18)}")
print(f"  span_tree  = φ³³               = {mp.nstr(span_tree, 18)}  (= L₃₃ + φ⁻³³, L₃₃ = 7881196)")
import sympy as _sp
_lucas = [2, 1]
for _ in range(32):
    _lucas.append(_lucas[-1] + _lucas[-2])
assert _lucas[33] == 7881196, _lucas[33]
assert abs(span_tree - (7881196 + PHI ** -33)) < mp.mpf("1e-40"), "φ³³ = L₃₃ + φ⁻³³ 恆等失敗"
print(f"  span_prod  = span_chain·span_tree = {mp.nstr(span_prod, 18)}")
t1_pass = span_prod > 8e4
print(f"  判：{'✅ T1 PASS（裕度 ' + mp.nstr(span_prod/8e4, 8) + '×）' if t1_pass else '🔴 T1 FAIL'}")

# 所需 Δℓ（純結構下限：R > span_chain 者必須有樹因子）
print("\n[T1b] 各比之 Δℓ 結構下限（ceiling gate ①）")
required_dl = {}
for hi, lo in RATIOS:
    R = mp.mpf(MASS[hi]) / mp.mpf(MASS[lo])
    need = 0 if R <= span_chain else int(mp.floor(mp.log(R / span_chain) / LOGPHI)) + 1
    required_dl[f"{hi}/{lo}"] = {"R": mp.nstr(R, 12), "min_abs_dl": need}
    print(f"  {hi:>3}/{lo:<3} R = {mp.nstr(R, 10):>14}  ⟹ |Δℓ| ≥ {need}")

# ---------- 格點構造（完備可達集） ----------
g_np = np.array([float(gamma_mp(n)) for n in range(1, ND + 1)], dtype=np.float64)
logg = np.log(g_np)
pairs = [(a, b) for a in range(ND) for b in range(a + 1, ND)]   # γ_b/γ_a ≥ 1
print(f"\n[G] 完備可達集：L ∈ {{0}} ∪ {{log γ_b/γ_a}}（947 值）× ±1 × Δℓ ∈ [−33,33]")
log_ratio_pairs = np.array([logg[b] - logg[a] for a, b in pairs], dtype=np.float64)
L_all = np.concatenate([[0.0], log_ratio_pairs])
dls = np.arange(-33, 34, dtype=np.float64)
lattice = np.unique(np.concatenate([(L_all[:, None] + dls[None, :] * float(LOGPHI)).ravel(),
                                    (-L_all[:, None] + dls[None, :] * float(LOGPHI)).ravel()]))
N_PTS = lattice.size
print(f"    格點數 = {N_PTS}｜log 範圍 = [{lattice[0]:.6f}, {lattice[-1]:.6f}]")

# 相鄰間距
gaps = np.diff(lattice)
print(f"    最近鄰間距：median = {np.median(gaps):.3e}｜min = {gaps.min():.3e}｜"
      f"q01 = {np.quantile(gaps,0.01):.3e}")

# ---------- 排序池自檢（skill §4b‴：200 目標｜searchsorted vs 解析取整，兩條獨立算法） ----------
rng = np.random.default_rng(SEED + 1)
test_targets = np.log(rng.uniform(0.00051099895, 172.69, 200))
LP = float(LOGPHI)
n_ok = 0
maxdiff = 0.0
for t in test_targets:
    d_fast = np.abs(lattice - t).min()
    # 獨立算法：對每個 base L（含 0）與 ±1 解析取最近 Δℓ（四捨五入後 clip），再取 min
    best_b = np.inf
    for sgn in (1.0, -1.0):
        dl_hat = np.clip(np.round((t - sgn * L_all) / LP), -33, 33)
        best_b = min(best_b, float(np.abs(t - (sgn * L_all + dl_hat * LP)).min()))
    d_brute = best_b
    maxdiff = max(maxdiff, abs(d_fast - d_brute))
    if abs(d_fast - d_brute) <= 1e-12:
        n_ok += 1
print(f"    [自檢] searchsorted 池 vs 解析取整（兩條獨立算法）：{n_ok}/200 一致"
      f"｜max|差| = {maxdiff:.2e}{' ✅' if n_ok == 200 else ' 🔴'}")
assert n_ok == 200, "密度池自檢失敗 ⟹ 數字作廢"

# ---------- null：P(單目標命中 ≤ ε) ----------
# 目標域 = [ln m_e, ln m_t]（同 M14 §40.3）
lo_dom, hi_dom = np.log(0.00051099895), np.log(172.69)
draws = np.log(rng.uniform(np.exp(lo_dom), np.exp(hi_dom), NMC))
idx = np.searchsorted(lattice, draws)
idx = np.clip(idx, 1, N_PTS - 1)
d_near = np.minimum(np.abs(lattice[idx] - draws), np.abs(lattice[idx - 1] - draws))
print(f"\n[NULL] 10⁷ 隨機目標（log-uniform [{lo_dom:.4f}, {hi_dom:.4f}]）")
null_p = {}
for eps in EPS_LIST:
    cnt = int(np.count_nonzero(d_near <= eps))
    p = cnt / NMC
    z_disc = "≤1e−7 ✅ 可作證據" if p <= 1e-7 else "🔴 凑數級（不可作證據）"
    # 解析交叉核對
    analytic = N_PTS * 2 * eps / (hi_dom - lo_dom)
    null_p[f"{eps:.0e}"] = {"p_mc": p, "p_analytic": analytic, "n_hits_mc": cnt,
                            "discriminating": bool(p <= 1e-7)}
    print(f"  ε = {eps:.0e}｜P(hit) = {p:.6e}（analytic {analytic:.3e}）"
          f"｜期望命中/目標 = {p:.3e}  {z_disc}")
print(f"  ⟹ 最小可量之 P = {1/NMC:.1e}（10⁷ 下限）；ε 判別力上限由此界定")

# ---------- 觀測比之格點歸屬 ----------
print("\n[GATE②] 觀測比 → 乘積譜格點")
print(f"  {'ratio':>9} {'R':>14} {'best|Δlog|':>13} {'Δℓ':>5} {'(a,b)':>7}  ε-pass")
rows = []
for hi, lo in RATIOS:
    R = mp.mpf(MASS[hi]) / mp.mpf(MASS[lo])
    lr = float(mp.log(R))
    j = int(np.argmin(np.abs(lattice - lr)))
    best_f = abs(lattice[j] - lr)
    # 精確復原 (base L, sign, Δℓ, 站對)（mpmath）
    best = None
    for i, L0 in enumerate(L_all):
        for sgn in (+1.0, -1.0):
            dl = (lr - sgn * float(L0)) / float(LOGPHI)
            dl_r = round(dl)
            if abs(dl_r) > 33:
                continue
            dev = abs(lr - (sgn * float(L0) + dl_r * float(LOGPHI)))
            if best is None or dev < best[0]:
                best = (dev, dl_r, sgn, i)
    dev, dl_r, sgn, i0 = best
    if i0 == 0:
        a1, b1 = 0, 0          # 同模跨層（L=0）
    else:
        a1, b1 = pairs[i0 - 1][0] + 1, pairs[i0 - 1][1] + 1
    passed = [f"{e:.0e}" for e in EPS_LIST if dev <= e]
    rows.append({"ratio": f"{hi}/{lo}", "R": mp.nstr(R, 12), "best_abs_dlog": dev,
                 "delta_l": int(dl_r), "gamma_pair": [a1, b1], "sign": int(sgn),
                 "eps_passed": passed,
                 "chain_only_impossible": bool(R > span_chain)})
    pair_s = "same-mode" if a1 == 0 else f"({a1},{b1})"
    print(f"  {hi:>4}/{lo:<4} {mp.nstr(R,10):>14} {dev:>13.3e} {dl_r:>5} "
          f"{pair_s:>10} s{sgn:+.0f}  {','.join(passed) if passed else '—'}")

n_eps6 = sum(1 for r in rows if "1e-06" in r["eps_passed"])
n_eps2 = sum(1 for r in rows if "1e-02" in r["eps_passed"])
print(f"\n  於 ε = 1e−6（真判別級）：{n_eps6}/8 命中")
print(f"  於 ε = 1e−2（01 §二 T3 之 1% 門檻）：{n_eps2}/8 命中 "
      f"⟹ 但 null P = {null_p['1e-02']['p_mc']:.3e}/目標（~{null_p['1e-02']['p_mc']*8:.2f} 次/8 比）"
      f" ⟹ 該門檻零鑑別力，命中一律标 C")

# ---------- distinct λ 與近簡併 ----------
print("\n[DEG] 乘積譜簡併結構")
lam_logs = []
for a in range(ND):
    for m in range(KLEVEL):
        lam_logs.append(float(mp.log(gamma_mp(a + 1)) + (mp.mpf(583) / 2 - m) * LOGPHI))
lam_logs = np.sort(np.array(lam_logs))
lam_gaps = np.diff(lam_logs)
print(f"  1496 個 λ 之相鄰 log 間距：min = {lam_gaps.min():.3e}｜median = {np.median(lam_gaps):.3e}")
print(f"  （λ_(n,m) = γ_n·μ_m；γ 與 φ 幂之獨立性 ⟹ 除 (n,m)=(44,m) 之 γ=4 外無精確簡併）")

# ---------- 輸出 ----------
out = {
    "script": "01_capacity_and_lattice.py", "dps_mp": 50, "N_lattice": int(N_PTS),
    "T1": {"span_chain": mp.nstr(span_chain, 20), "span_tree": mp.nstr(span_tree, 20),
           "span_prod": mp.nstr(span_prod, 20), "pass": bool(t1_pass),
           "margin": mp.nstr(span_prod / 8e4, 12)},
    "T1b_min_dl": required_dl,
    "null": {"NMC": NMC, "seed": SEED, "domain": [lo_dom, hi_dom], "by_eps": null_p},
    "gate2_ratios": rows,
    "n_pass_1e6": n_eps6, "n_pass_1e2": n_eps2,
    "selfcheck_200": n_ok,
    "lambda_log_gaps": {"min": float(lam_gaps.min()), "median": float(np.median(lam_gaps))},
}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "01_capacity_lattice.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("\n[OUT] data/01_capacity_lattice.json")
print("=" * 90)
sys.exit(0)
