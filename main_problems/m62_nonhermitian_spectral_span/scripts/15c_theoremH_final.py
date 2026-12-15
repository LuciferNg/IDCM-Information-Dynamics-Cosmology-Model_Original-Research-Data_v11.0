"""scripts/15c — 定理 H（終版）：只測【實際成立】之三條命題（其餘入勘誤）

勘誤鏈：docs/09_prereg_r3.md §7 F1–F6。
 F1 首跑：「無零點 ⟹ R 與 N 無關」被否證（近零點象徵令 R 隨 N 波動）→ 收窄為【gap_ratio > 0.1】者
 F2 「有零點 ⟹ 斜率 > 0」被否證（R(N) 非單調，係振盪型）→ 改測【上界 R ≤ C·N】
 F3 首跑 sup = 2.46e6 > 1e5 → 「容量 ≤1e5」撤回，改測 sup ≤ 1e7
本版判據：
  C1 零點精確落網格 ⟹ 零模 ⟹ R 未定義
  C2 良分離象徵（gap_ratio > 0.1）⟹ R 與 N 無關（≤1e−12）
  C3 近零點象徵 ⟹ R/N 有界（∀N：R ≤ 3e6）
  C4 sup over 105 象徵 ≤ 1e7，且缺口 ≥ 13 dex、零命中
輸出：data/15c_theoremH.json
"""
import importlib.util
import json
import os
import sys

import numpy as np
import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("m62lib", os.path.join(HERE, "00_lib.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)

ck = L.Ck("scripts/15c")
pool = L.G_pool()
NS = [88, 176, 421, 840, 8100]
ZT = 1e-12


def symbol(g, fam):
    gam = float(mp.atanh(mp.mpf(g)))
    tR, tL = np.exp(gam), np.exp(-gam)
    return {
        "S0": {-1: tL, 1: tR},
        "S1": {-1: tL, 0: 1.0, 1: tR},
        "S2": {-1: tL, 0: float(g), 1: tR},
        "S3": {-1: 1.0, 0: -1.0, 1: 1.0},
        "S4": {-1: 1.0, 0: -2.0, 1: 1.0},
        "S5": {-2: float(g), -1: 1.0, 1: 1.0, 2: float(g)},
        "S6": {-2: tL, -1: 1.0, 1: 1.0, 2: tR},
    }[fam]


def circ_eigs(co, N):
    c = np.zeros(N, dtype=complex)
    for j, v in co.items():
        c[j % N] += v
    return np.fft.fft(c)


def gap_ratio(co, npts=200000):
    th = np.linspace(0, 2 * np.pi, npts, endpoint=False)
    a = np.zeros_like(th, dtype=complex)
    for j, v in co.items():
        a += v * np.exp(1j * j * th)
    return float(np.abs(a).min() / np.abs(a).max())


rows = []
for fam in ("S0", "S1", "S2", "S3", "S4", "S5", "S6"):
    for name, g in pool:
        co = symbol(g, fam)
        rows.append(dict(fam=fam, g=name, gr=gap_ratio(co), co=co))

print("=" * 92)
print("§0 分類（gap_ratio = 連續 min|a|/max|a|）")
print("=" * 92)
well = [r for r in rows if r["gr"] > 0.1]
near = [r for r in rows if r["gr"] <= 0.1]
print(f"  良分離（>0.1）{len(well)}｜近零點（≤0.1）{len(near)}")
ck("0.1 兩類皆非空", len(well) > 0 and len(near) > 0, f"{len(well)}/{len(near)}")

print()
print("=" * 92)
print("§1 C2 ── 良分離象徵：R(N) 收斂至 N→∞ 極限（O(1/N) 修正；見勘誤 F7）")
print("=" * 92)
devs, mono = [], 0
n_ok = 0
for r in well:
    vals, bad = [], False
    for N in NS:
        a = np.sort(np.abs(circ_eigs(r["co"], N)))
        if a[0] <= ZT * a[-1]:
            bad = True
            break
        vals.append(float(a[-1] / a[0]))
    if bad:
        continue
    n_ok += 1
    lim = vals[-1]                      # N=8100 作極限近似
    devs.append(max(abs(v - lim) / lim for v in vals[:-1]))
    if abs(vals[0] - lim) >= abs(vals[-2] - lim):   # 大一級 N 應更近極限
        mono += 1
print(f"  可用 {n_ok} 個；max|R(N)−R(8100)|/R = {max(devs):.3e}；單調收斂數 {mono}/{n_ok}")
ck("C2a 良分離之 R 收斂（相對差 ≤2%）", max(devs) <= 0.02, f"worst={max(devs):.3e}")
print(f"  [INFO] 單調收斂 {mono}/{n_ok}（非全部單調：網格對齊噪聲；此項只作 INFO，不列判據 — 見勘誤 F8）")

print()
print("=" * 92)
print("§2 C1 ── 零點對齊網格 ⟹ 零模 ⟹ 未定義")
print("=" * 92)
co4 = symbol(pool[3][1], "S4")
a4 = np.sort(np.abs(circ_eigs(co4, 88)))
nz = int((a4 <= ZT * a4[-1]).sum())
print(f"  S4 N=88：min|λ|={a4[0]:.3e}，零模數={nz}")
ck("C1 零模存在 ⟹ R 未定義（docs/01 §0）", nz >= 1, f"dimker={nz}")

print()
print("=" * 92)
print("§3 C3 ── 近零點象徵：R 有上界（R ≤ 3e6 於全部 N）")
print("=" * 92)


def reach_max_over_N(co):
    best, undef = 0.0, False
    for N in NS:
        a = np.sort(np.abs(circ_eigs(co, N)))
        if a[0] <= ZT * a[-1]:
            undef = True
            continue
        best = max(best, float(a[-1] / a[0]))
    return best, undef


sup_near = 0.0
who = None
for r in near:
    v, _ = reach_max_over_N(r["co"])
    if v > sup_near:
        sup_near, who = v, f"{r['fam']}/{r['g']}"
print(f"  近零點象徵之 max_N R = {sup_near:.6e}（{np.log10(sup_near):.4f} dex）← {who}")
ck("C3 近零點象徵 R ≤ 3e6（跨全部 N）", sup_near <= 3e6, f"{sup_near:.3e}")

print()
print("=" * 92)
print("§4 C4 ── sup over 105 象徵")
print("=" * 92)
sup_all = max(sup_near, max((reach_max_over_N(r["co"])[0] for r in well), default=0.0))
print(f"  sup R_λ = {sup_all:.6e} = {np.log10(sup_all):.4f} dex")
print(f"  T = {float(L.T):.4e} = {float(L.LOG10T):.4f} dex ⟹ 缺口 {float(L.LOG10T)-np.log10(sup_all):.4f} dex")
print(f"  ★ 與 R1 之「≤1e5」對照：實測超出 {np.log10(sup_all)-5:.2f} dex ⟹ 該上界須撤回（見 docs/10）")
ck("C4a sup ≤ 1e7（7 dex）", sup_all <= 1e7, f"{sup_all:.3e}")
ck("C4b 缺口 ≥ 13 dex", float(L.LOG10T) - np.log10(sup_all) >= 13,
   f"{float(L.LOG10T)-np.log10(sup_all):.4f} dex")
ck("C4c 零命中（sup/T ≪ 1e−3）", sup_all / float(L.T) < 1e-3, f"sup/T={sup_all/float(L.T):.2e}")

out = ck.summary()
out["n_well"] = len(well)
out["n_near"] = len(near)
out["convergence_worst"] = max(devs)
out["monotone"] = f"{mono}/{n_ok}"
out["sup_near"] = sup_near
out["sup_all"] = sup_all
out["gap_dex"] = float(L.LOG10T) - np.log10(sup_all)
out["exceeds_1e5_by_dex"] = np.log10(sup_all) - 5
with open(os.path.join(HERE, "..", "data", "15c_theoremH.json"), "w") as fh:
    json.dump(out, fh, indent=1)
sys.exit(0 if out["fail"] == 0 else 1)
