#!/usr/bin/env python3
"""M1 scripts/08 — 入站 handoff 裁定所需之獨立重算（第二輪）

處理 4 封入境（M15／M13／M10／M19）所需數字：
  A. M19：「σ 支撐坍縮為單模（σ = C_f·e_n）」是否存在任何費米子實例？
     ⟹ ρ(m; k=1, ε) 對 9 費米子（ε = 1e−2 / 1e−3 / 1e−4）＋各粒最近單模 dev
  B. M13：α=(1,2,4) 三模式若作 mode-set 身份宣稱 ⟹ k=3 coverage（引用 scripts/07 之值並複核）
  C. M13／比值型預言之專屬閘：獨立重算 M4 docs/20 之 F1 比值族 coverage（γ_a/γ_b，±0.1%，log-uniform 1e−2…1e4）
輸出：data/08_handoff_adjudication.json
"""
import json
import math
import os

from mpmath import mp, mpf, cos, pi

mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

N = 44
G_MP = [2 - 2 * cos(mpf(n) * pi / 44) for n in range(1, N + 1)]
G_F = [float(x) for x in G_MP]

with open(os.path.join(DATA, "01_multiplicity.json"), encoding="utf-8") as fh:
    d01 = json.load(fh)
with open(os.path.join(DATA, "04_three_chain.json"), encoding="utf-8") as fh:
    d04 = json.load(fh)
with open(os.path.join(DATA, "07_downstream.json"), encoding="utf-8") as fh:
    d07 = json.load(fh)

out = {"meta": {"script": "08_handoff_adjudication", "sum_gamma": 90}, "checks": []}
ck = []

# ---------------- A. 單模支撐是否存在 ----------------
names = ["e", "mu", "tau", "u", "d", "s", "c", "b", "t"]
rows = {}
for nm in names:
    t = mpf(d01["rows"][nm]["target_units"])
    devs = [(abs(g - t) / t, n) for n, g in enumerate(G_MP, 1)]
    bd, bn = min(devs)
    rec = {"t": mp.nstr(t, 12), "nearest_mode": bn, "nearest_dev": mp.nstr(bd, 6)}
    for eps in ("1e-2", "1e-3", "1e-4"):
        e = mpf(eps)
        rec[f"rho_k1_e{eps}"] = sum(1 for g in G_MP if abs(g - t) <= e * t)
    rows[nm] = rec
out["A_single_mode_support"] = rows

total_k1 = sum(rows[nm]["rho_k1_e1e-3"] for nm in names)
total_k1_2 = sum(rows[nm]["rho_k1_e1e-2"] for nm in names)
ck.append(("A_no_single_mode_at_1e-3", total_k1 == 0))
ck.append(("A_only_mu_at_1e-2_rho2", total_k1_2 == 2 and rows["mu"]["rho_k1_e1e-2"] == 2))
min_dev = min(mpf(rows[nm]["nearest_dev"]) for nm in names)
out["A_verdict"] = {
    "total_rho_k1_e1e-3": total_k1, "total_rho_k1_e1e-2": total_k1_2,
    "min_dev_over_9": mp.nstr(min_dev, 6),
    "ruling": "ρ(m;k=1,1e−3) 對 9 費米子全 0；放寬至 1e−2 只有 μ（ρ=2，模 37/38 皆在帶內 ⟹ 不唯一），"
              "其餘最小 dev 4.65%%（u）⟹ 『σ 支撐坍縮為單模』至多係 μ 之 1%% 級近似，且連該近似都不唯一 ⟹ "
              "k_q 不可建基於單模支撐（M19 發還成立，並須再降一級）",
}
ck.append(("A_min_dev_is_mu_0.83pct", abs(min_dev - mpf("0.00833302")) < mpf("1e-4")))

# ---------------- B. k=3 身份宣稱之閘 ----------------
cov3 = {k: d07["P3_coverage"]["3"][k] for k in ("uniform_t", "loguniform_pool", "loguniform_M4conv")}
out["B_k3_gate"] = {"coverage": cov3, "threshold": 0.1,
                    "pass_uniform": cov3["uniform_t"] <= 0.1,
                    "ruling": "α=(1,2,4) 若作 3 模式身份宣稱 ⟹ coverage(k=3) = %.3f%%（uniform）／%.3f%%（log-uniform）"
                              " 皆 > 10%% ⟹ 不合格" % (cov3["uniform_t"] * 100, cov3["loguniform_pool"] * 100)}
ck.append(("B_k3_fails_gate", not out["B_k3_gate"]["pass_uniform"]))

# ---------------- C. 比值族 F1 之獨立重算（M4 docs/20 慣例）----------------
BAND = 0.001                      # ±0.1%
LO, HI = 1e-2, 1e4                # M4 慣例域
ratios = []
for a in range(1, N + 1):
    for b in range(1, N + 1):
        ratios.append(G_F[a - 1] / G_F[b - 1])
ratios.sort()

iv = []
for r in ratios:
    lo, hi = r * (1 - BAND), r * (1 + BAND)
    lo = max(lo, LO)
    hi = min(hi, HI)
    if hi > lo > 0:
        iv.append((lo, hi))
iv.sort()
tot = 0.0
cur_lo, cur_hi = iv[0]
for lo, hi in iv[1:]:
    if lo <= cur_hi:
        cur_hi = max(cur_hi, hi)
    else:
        tot += math.log(cur_hi / cur_lo)
        cur_lo, cur_hi = lo, hi
tot += math.log(cur_hi / cur_lo)
cov_F1 = tot / math.log(HI / LO)

BANDS = [1e-3, 1e-6, 1e-8]


def f1_cov(band):
    iv2 = []
    for r in ratios:
        lo, hi = max(r * (1 - band), LO), min(r * (1 + band), HI)
        if hi > lo > 0:
            iv2.append((lo, hi))
    iv2.sort()
    t2, cl, ch = 0.0, iv2[0][0], iv2[0][1]
    for lo, hi in iv2[1:]:
        if lo <= ch:
            ch = max(ch, hi)
        else:
            t2 += math.log(ch / cl)
            cl, ch = lo, hi
    t2 += math.log(ch / cl)
    return t2 / math.log(HI / LO)


cov_by_band = {b: f1_cov(b) for b in BANDS}
out["C_cov_by_band"] = {f"{b:.0e}": v for b, v in cov_by_band.items()}
ck.append(("C_band_monotone", cov_by_band[1e-3] > cov_by_band[1e-6] > cov_by_band[1e-8]))

out["C_ratio_pool"] = {
    "family": "F1 = {γ_a/γ_b : 1≤a,b≤44}（1936 值）",
    "band": "±0.1%", "measure": "log-uniform over [1e−2, 1e4]（M4 docs/20 慣例）",
    "n_ratios": len(ratios), "min_ratio": min(ratios), "max_ratio": max(ratios),
    "coverage_recomputed": cov_F1,
    "m4_reported": 0.2061,
    "agree_rel": abs(cov_F1 - 0.2061) / 0.2061,
    "ruling": "M1 獨立重算 F1 覆蓋率 = %.4f%%（M4 報 20.61%%，相對差 %.1f%%）⟹ 比值型預言之專屬閘可沿用，"
              "但須報『比值族 pool＋band＋測度』" % (cov_F1 * 100, abs(cov_F1 - 0.2061) / 0.2061 * 100),
}
ck.append(("C_F1_recompute_within_5pct", abs(cov_F1 - 0.2061) / 0.2061 < 0.05))

out["checks"] = [{"name": n, "pass": bool(p)} for n, p in ck]
out["summary"] = {"total": len(ck), "pass": sum(1 for _, p in ck if p)}

with open(os.path.join(DATA, "08_handoff_adjudication.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)

print(json.dumps(out["summary"], ensure_ascii=False))
print(f"{'粒子':>4} {'m/M₀':>16} {'最近模':>6} {'dev':>9} {'ρ(k1,1e−2)':>10} {'ρ(k1,1e−3)':>10}")
for nm in names:
    r = rows[nm]
    print(f"{nm:>4} {r['t']:>16} {r['nearest_mode']:>6} {r['nearest_dev']:>9} "
          f"{r['rho_k1_e1e-2']:>10} {r['rho_k1_e1e-3']:>10}")
print()
print("B k=3 coverage (%):", {k: round(v * 100, 3) for k, v in cov3.items()})
print("C F1 覆蓋率（1e−3/1e−6/1e−8）:", {f"{b:.0e}": round(v*100,6) for b,v in cov_by_band.items()})
print("C F1 覆蓋率重算 = %.4f%%  vs M4 20.61%%（相對差 %.2f%%）" % (cov_F1 * 100, abs(cov_F1 - 0.2061) / 0.2061 * 100))