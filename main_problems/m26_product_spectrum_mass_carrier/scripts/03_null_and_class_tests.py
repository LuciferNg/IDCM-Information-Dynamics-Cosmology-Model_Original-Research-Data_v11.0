#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/03 — R3：MC null（10⁷）＋ 類級（class-level）檢定 ＋ 絕對標度容量閘

A. MC null（10⁷，固定 seed）：
   A1 無限制：9 個費米子隨機落 1496 態（允許重用 = 更寬鬆 null）
   A2 扇區尊重：ℓ = ℓ_σ 固定、n 隨機 1..44（＝任何「扇區釘層 + 鏈模選擇」律之 null）
   統計量 k = 8 個比中落 ε 內之個數（log 空間容差）
   ⟹ 判據：律要「生」需 null z ≥ 5

B. 類級檢定（覆蓋整個「結構 Δℓ 集合」類，唔止 8 條律）：
   D = {0, ±7, ±11, ±14, ±22, ±33}（三釘層 {0,11,33} 之差集 ∪ L₄=7 世代階梯）
   對每比計 min dev over (a,b)∈946 × Δℓ∈D
   判死條件：若某比之最佳 dev > 1% ⟹ 該類（Δℓ ∈ D）對該比結構上不可能

C. 三角一致性（最佳逐比解可否由【單一】指派同時實現）：
   兩條三角 (u,t,c)（比 t/u, c/u, t/c）與 (e,μ,τ)（τ/e, μ/e, τ/μ）
   ⟹ 需 Δℓ_additive；逐比最佳解之 Δℓ 若不可加 ⟹ 逐比最佳 ≠ 單一指派後果

D. 絕對標度容量：Λ 之值域 vs 觀測 m/M₀ 之值域（dex 差）

執行：/usr/bin/python3 scripts/03_null_and_class_tests.py
輸出：data/03_null_class.json
"""
import hashlib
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
NDL = mp.mpf(583) / 2
PHI = (1 + mp.sqrt(5)) / 2
LOGPHI = float(mp.log(PHI))
EPS = [1e-6, 1e-4, 1e-3, 1e-2]
NMC = 10_000_000
CHUNK = 1_000_000
SEED = 261128

MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
ORDER = ["u", "d", "s", "c", "b", "t", "e", "mu", "tau"]
RATIOS = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"),
          ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]
LED = {"Up": 0, "Down": 11, "Lepton": 33}
SECTOR_OF = {"u": "Up", "c": "Up", "t": "Up", "d": "Down", "s": "Down", "b": "Down",
             "e": "Lepton", "mu": "Lepton", "tau": "Lepton"}

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 94)
print("M26 scripts/03 — MC null（10⁷）＋ 類級檢定 ＋ 絕對標度容量閘")
print(f"script sha256 = {sha}｜seed = {SEED}")
print("=" * 94)

# ---------- 態表 ----------
states = []          # (n, ℓ, logΛ)
for l in range(KLEVEL):
    for n in range(1, ND + 1):
        lv = float(mp.log(4 * mp.sin(mp.pi * n / NRING) ** 2) + (NDL - l) * mp.log(PHI))
        states.append((n, l, lv))
states_log = np.array([s[2] for s in states], dtype=np.float64)
NS = len(states)
assert NS == ND * KLEVEL == 1496
print(f"\n態表：{NS} 態（44 鏈模 × 34 樹層）")

obs_log = {f"{h}/{l}": float(mp.log(mp.mpf(MASS[h]) / mp.mpf(MASS[l]))) for h, l in RATIOS}
print("觀測比 log：" + "｜".join(f"{k}={v:.5f}" for k, v in obs_log.items()))

# ---------- A. MC null ----------
rng = np.random.default_rng(SEED)
lab_hi = [ORDER.index(h) for h, _ in RATIOS]
lab_lo = [ORDER.index(l) for _, l in RATIOS]
obs_arr = np.array([obs_log[f"{h}/{l}"] for h, l in RATIOS])

# A2 之索引池：扇區固定 ℓ，n 隨機
pool2 = {}
for sec, l in LED.items():
    idx = [i for i, (n, lv_l, _) in enumerate(states) if lv_l == l]
    pool2[sec] = np.array(idx)
print(f"\n[A2] 扇區池大小：Up(ℓ=0)={len(pool2['Up'])}｜Down(ℓ=11)={len(pool2['Down'])}"
      f"｜Lepton(ℓ=33)={len(pool2['Lepton'])}")

results = {}
for tag, sector_pinned in (("A1", False), ("A2", True)):
    hist = {f"{e:.0e}": np.zeros(9, dtype=np.int64) for e in EPS}
    best_maxdev = np.inf
    n_done = 0
    for _ in range(NMC // CHUNK):
        if sector_pinned:
            idx = np.empty((CHUNK, 9), dtype=np.int32)
            for j, p in enumerate(ORDER):
                idx[:, j] = rng.choice(pool2[SECTOR_OF[p]], size=CHUNK, replace=True)
        else:
            idx = rng.integers(0, NS, size=(CHUNK, 9), dtype=np.int32)
        lg = states_log[idx]
        diff = np.abs(lg[:, lab_hi] - lg[:, lab_lo] - obs_arr[None, :])   # (CHUNK, 8)
        best_maxdev = min(best_maxdev, float(diff.max(axis=1).min()))
        for e in EPS:
            k = (diff <= e).sum(axis=1)
            hist[f"{e:.0e}"] += np.bincount(k, minlength=9)
        n_done += CHUNK
    print(f"\n[{tag}] null 完成 {n_done:.0e} 樣本（{'扇區尊重' if sector_pinned else '無限制'}）"
          f"｜最佳樣本 max|Δlog| = {best_maxdev:.4e}")
    rs = {}
    for e in EPS:
        h = hist[f"{e:.0e}"]
        p0 = h[0] / n_done
        p8 = h[8] / n_done
        mean_k = float((np.arange(9) * h).sum() / n_done)
        rs[f"{e:.0e}"] = {"hist_k": h.tolist(), "P_k_ge_1": 1 - p0, "P_k_eq_8": p8,
                          "P_k_ge_6": float(h[6:].sum() / n_done), "mean_k": mean_k}
        print(f"   ε={e:.0e}｜E[k]={mean_k:.3f}｜P(k≥1)={1-p0:.4e}｜P(k≥6)={h[6:].sum()/n_done:.3e}"
              f"｜P(k=8)={p8:.3e}")
    results[tag] = rs

# ---------- B. 類級檢定：Δℓ ∈ D ----------
D = sorted({0, 7, -7, 11, -11, 14, -14, 22, -22, 33, -33})
print(f"\n[B] 類級：Δℓ ∈ D = {D}")
g_np = np.array([float(4 * mp.sin(mp.pi * n / NRING) ** 2) for n in range(1, ND + 1)])
logg = np.log(g_np)
pairs = [(a, b) for a in range(ND) for b in range(a + 1, ND)]
log_ratio_pairs = np.array([logg[b] - logg[a] for a, b in pairs])
L_ALL = np.concatenate([[0.0], log_ratio_pairs])   # L=0 = 同模跨層（φ^Δℓ）
class_rows = []
print(f"  {'ratio':>9} {'R':>13} {'best dev (D)':>14} {'Δℓ':>5} {'(a,b)':>7}  判")
for h, l in RATIOS:
    R = mp.mpf(MASS[h]) / mp.mpf(MASS[l])
    lr = float(mp.log(R))
    best = None
    for dl in D:
        for sgn in (1.0, -1.0):
            d = np.abs(np.exp(sgn * L_ALL + dl * LOGPHI - lr) - 1.0)
            j = int(np.argmin(d))
            if best is None or d[j] < best[0]:
                pr = [0, 0] if j == 0 else [pairs[j - 1][0] + 1, pairs[j - 1][1] + 1]
                best = (float(d[j]), dl, pr, sgn)
    dev, dl, (a1, b1), sgn = best
    verdict = "類內命中(≤1%)" if dev <= 1e-2 else "類內不可能(>1%)"
    class_rows.append({"ratio": f"{h}/{l}", "dev": dev, "dl": dl, "pair": [a1, b1],
                       "sign": int(sgn), "pass_1pct": dev <= 1e-2})
    ps = "same" if a1 == 0 else f"({a1},{b1})"
    print(f"  {h:>4}/{l:<4} {mp.nstr(R,10):>13} {dev:>14.3e} {dl:>5} {ps:>9} s{sgn:+.0f}  {verdict}")
n_cls_pass = sum(1 for r in class_rows if r["pass_1pct"])
print(f"  ⟹ Δℓ ∈ D 類：{n_cls_pass}/8 比可達 1%；其餘結構上不可能（與指派無關）")

# ---------- C. 三角一致性 ----------
print("\n[C] 三角一致性（逐比最佳解可否由單一指派實現）")
tri = {"u,t,c": [("t", "u"), ("c", "u"), ("t", "c")],
       "e,μ,τ": [("tau", "e"), ("mu", "e"), ("tau", "mu")]}
cons_rows = {}
for name, rs in tri.items():
    best = {}
    for h, l in rs:
        lr = obs_log[f"{h}/{l}"]
        bb = None
        for j0, L0 in enumerate(L_ALL):
            for sgn in (1.0, -1.0):
                dlf = (lr - sgn * float(L0)) / LOGPHI
                dl_r = round(dlf)
                if abs(dl_r) > 33:
                    continue
                dev = abs(np.exp(sgn * float(L0) + dl_r * LOGPHI - lr) - 1)
                if bb is None or dev < bb[0]:
                    pr = [0, 0] if j0 == 0 else [pairs[j0 - 1][0] + 1, pairs[j0 - 1][1] + 1]
                    bb = (dev, dl_r, pr, sgn)
        best[f"{h}/{l}"] = bb
    # 可加性：t/u 之 Δℓ 應等於 (t/c) + (c/u)；τ/e = (τ/μ) + (μ/e)
    keys = [f"{h}/{l}" for h, l in rs]
    lhs, r1, r2 = best[keys[0]][1], best[keys[1]][1], best[keys[2]][1]
    ok = (lhs == r1 + r2)
    cons_rows[name] = {"best": {k: {"dev": v[0], "dl": int(v[1]), "pair": v[2], "sign": int(v[3])}
                                for k, v in best.items()},
                       "additivity": {"lhs_dl": int(lhs), "rhs_sum": int(r1 + r2), "ok": bool(ok)}}
    print(f"  {name}: Δℓ 最佳 = {[(k, int(best[k][1])) for k in keys]}")
    print(f"       可加性 {lhs} vs {r1}+{r2} = {r1+r2} ⟹ {'一致' if ok else '🔴 不一致（逐比最佳唔可能同源）'}")

# ---------- D. 絕對標度容量 ----------
M0 = mp.mpf("0.027900915")
print("\n[D] 絕對標度容量（Λ vs m/M₀）")
lam_min = min(mp.mpf(4) * mp.sin(mp.pi * n / NRING) ** 2 * PHI ** (NDL - l)
              for n in (1, 44) for l in (0, 33))
lam_max = max(mp.mpf(4) * mp.sin(mp.pi * n / NRING) ** 2 * PHI ** (NDL - l)
              for n in (1, 44) for l in (0, 33))
mr_lo = min(mp.mpf(v) / M0 for v in MASS.values())
mr_hi = max(mp.mpf(v) / M0 for v in MASS.values())
dex_lam = mp.log10(lam_max / lam_min)
dex_obs = mp.log10(mr_hi / mr_lo)
print(f"  Λ ∈ [{mp.nstr(lam_min,8)}, {mp.nstr(lam_max,8)}]（{mp.nstr(dex_lam,6)} dex）")
print(f"  m/M₀ ∈ [{mp.nstr(mr_lo,8)}, {mp.nstr(mr_hi,8)}]（{mp.nstr(dex_obs,6)} dex）")
gap = mp.log10(lam_min / mr_hi)
print(f"  ⟹ 值域無交集：Λ_min / (m_t/M₀) = 10^{mp.nstr(gap,6)}"
      f" ⟹ 乘積譜【只有無量綱比】可用；絕對質量接駁未定義（屬 M30/M8）")

# ---------- 輸出 ----------
out = {"script": "03_null_and_class_tests.py", "sha256": sha, "NMC": NMC, "seed": SEED,
       "null": results, "class_D": {"D": D, "rows": class_rows, "n_pass_1pct": n_cls_pass},
       "triangle_consistency": cons_rows,
       "absolute_scale": {"Lambda_range": [mp.nstr(lam_min, 10), mp.nstr(lam_max, 10)],
                          "m_over_M0_range": [mp.nstr(mr_lo, 10), mp.nstr(mr_hi, 10)],
                          "dex_gap": mp.nstr(gap, 8)}}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "03_null_class.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("\n[OUT] data/03_null_class.json")
print("=" * 94)
sys.exit(0)
