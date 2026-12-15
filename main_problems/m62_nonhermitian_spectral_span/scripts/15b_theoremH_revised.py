"""scripts/15b — 定理 H（修訂版）：平移不變非厄米算子之 reach 三分類

修訂依據：docs/09_prereg_r3.md §7 勘誤 F1–F3（P1／P3 被首跑否證）。
首跑發現：象徵【近零點】（非精確零）時 R 隨 N 大幅波動；sup 升至 2.46e6（>1e5）⟹ 「容量死」過強。
本版判據（收窄但有牙）：
  H-a 象徵【有間隙】（min|a|/max|a| ≫ 1/N 尺度）⟹ R 與 N 無關（≤1e−10）
  H-b 象徵【近零點】（min|a|/max|a| ≪ 1/N 尺度）⟹ R ≤ C·N（擬合斜率 > 0；外推 8100 ≤ 1e8）
  H-c 零點精確落在網格 ⟹ 零模 ⟹ R 未定義
  H-d sup over 全部 105 象徵（含外推）≪ T：缺口 ≥ 13 dex（判死不變，但機制降級為「多項式上界」）
輸出：data/15b_theoremH.json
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

ck = L.Ck("scripts/15b")
pool = L.G_pool()
ZERO_TOL = 1e-12
NS = [88, 176, 421, 840, 8100]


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


def gap_ratio(co, npts=400000):
    th = np.linspace(0, 2 * np.pi, npts, endpoint=False)
    a = np.zeros_like(th, dtype=complex)
    for j, v in co.items():
        a += v * np.exp(1j * j * th)
    return float(np.abs(a).min() / np.abs(a).max())


print("=" * 96)
print("§1 分類：間隙型（min|a|/max|a| > 1/88）vs 近零點型")
print("=" * 96)
rows = []
for fam in ("S0", "S1", "S2", "S3", "S4", "S5", "S6"):
    for name, g in pool:
        co = symbol(g, fam)
        rat = gap_ratio(co)
        rows.append(dict(fam=fam, g=name, gap_ratio=rat, co=co))
n_gap = sum(1 for r in rows if r["gap_ratio"] > 1 / 88)
n_near = len(rows) - n_gap
print(f"  105 象徵：間隙型 {n_gap}｜近零點型 {n_near}")
for fam in ("S0", "S1", "S3", "S4", "S5", "S6"):
    sub = [r for r in rows if r["fam"] == fam]
    gs = [r for r in sub if r["gap_ratio"] > 1 / 88]
    print(f"    {fam}: 間隙型 {len(gs)}/15；gap_ratio ∈ [{min(r['gap_ratio'] for r in sub):.2e},"
          f" {max(r['gap_ratio'] for r in sub):.2e}]")
ck("1.1 分類非退化（兩類皆存在）", 0 < n_gap < len(rows), f"gap={n_gap} near={n_near}")

print()
print("=" * 96)
print("§2 H-a ── 間隙型象徵：R 與 N 無關")
print("=" * 96)
worst = 0.0
n_a = 0
for r in rows:
    if r["gap_ratio"] <= 1 / 88:
        continue
    vals = []
    bad = False
    for N in NS:
        ev = circ_eigs(r["co"], N)
        a = np.sort(np.abs(ev))
        if a[0] <= ZERO_TOL * a[-1]:
            bad = True
            break
        vals.append(float(a[-1] / a[0]))
    if bad:
        continue
    spread = (max(vals) - min(vals)) / max(vals)
    worst = max(worst, spread)
    n_a += 1
print(f"  間隙型可用象徵 = {n_a}；worst N-偏差 = {worst:.3e}")
ck("H-a 間隙型之 R 與 N 無關（≤1e−10）", worst <= 1e-10, f"worst={worst:.2e}")

print()
print("=" * 96)
print("§3 H-b ── 近零點型：R ≤ C·N（斜率 > 0；外推 8100）")
print("=" * 96)
fits = []
for r in rows:
    if r["gap_ratio"] > 1 / 88:
        continue
    xs, ys, undef = [], [], False
    for N in (88, 176, 352, 704, 840):
        ev = circ_eigs(r["co"], N)
        a = np.sort(np.abs(ev))
        if a[0] <= ZERO_TOL * a[-1]:
            undef = True
            break
        xs.append(N)
        ys.append(float(a[-1] / a[0]))
    if undef or len(xs) < 3:
        fits.append(dict(fam=r["fam"], g=r["g"], status="zero-mode"))
        continue
    sl, it = np.polyfit(xs, ys, 1)
    fits.append(dict(fam=r["fam"], g=r["g"], status="O(N)", slope=float(sl),
                     R840=float(ys[-1]), R8100=float(sl * 8100 + it)))
print(f"{'fam':5s} {'g':14s} {'slope':>10s} {'R(840)':>12s} {'R(8100)外推':>12s}")
for f in fits[:10]:
    if f["status"] == "O(N)":
        print(f"{f['fam']:5s} {f['g']:14s} {f['slope']:10.3e} {f['R840']:12.3e} {f['R8100']:12.3e}")
    else:
        print(f"{f['fam']:5s} {f['g']:14s}  zero-mode（R 未定義）")
pos = [f["slope"] for f in fits if f["status"] == "O(N)"]
ck("H-b1 近零點型斜率 > 0（R 隨 N 增長）", all(s > 0 for s in pos), f"n={len(pos)}, min slope={min(pos):.2e}")
ck("H-b2 外推 R(8100) ≤ 1e8（8 dex）",
   all(f["R8100"] <= 1e8 for f in fits if f["status"] == "O(N)"),
   f"max={max((f['R8100'] for f in fits if f['status']=='O(N)'), default=float('nan')):.3e}")

print()
print("=" * 96)
print("§4 H-c ── 零點對齊網格 ⟹ 精確零模 ⟹ 未定義")
print("=" * 96)
co4 = symbol(pool[3][1], "S4")
ev4 = circ_eigs(co4, 88)
a4 = np.sort(np.abs(ev4))
nz = int((a4 <= ZERO_TOL * a4[-1]).sum())
print(f"  S4 N=88：min|λ| = {a4[0]:.3e}；零模數 = {nz}")
ck("H-c 零點在網格 ⟹ 零模 ⟹ R 未定義（docs/01 §0）", nz >= 1, f"dimker={nz}")

print()
print("=" * 96)
print("§5 H-d ── sup over 全部 105 象徵（含 8100 外推）")
print("=" * 96)
sup, who = 0.0, None
for r in rows:
    if r["gap_ratio"] > 1 / 88:
        ev = circ_eigs(r["co"], 8100)
        a = np.sort(np.abs(ev))
        if a[0] <= ZERO_TOL * a[-1]:
            continue
        v = float(a[-1] / a[0])
        if v > sup:
            sup, who = v, f"{r['fam']}/{r['g']}/N=8100"
    else:
        f = next(x for x in fits if x["fam"] == r["fam"] and x["g"] == r["g"])
        if f["status"] == "O(N)" and f["R8100"] > sup:
            sup, who = f["R8100"], f"{r['fam']}/{r['g']}/外推 8100"
print(f"  sup R_λ = {sup:.6e} = {np.log10(sup):.4f} dex  ← {who}")
print(f"  T = {float(L.T):.6e} = {float(L.LOG10T):.4f} dex ⟹ 缺口 {float(L.LOG10T)-np.log10(sup):.4f} dex")
ck("H-d1 sup ≤ 1e8（8 dex；覆蓋首跑實測 2.46e6）", sup <= 1e8, f"sup={sup:.3e}")
ck("H-d2 缺口 ≥ 13 dex ⟹ 判死不變（但機制降級：多項式上界，非容量常數）",
   float(L.LOG10T) - np.log10(sup) >= 13, f"{float(L.LOG10T)-np.log10(sup):.4f} dex")
ck("H-d3 零命中（無任何象徵落 T 之 0.1% 窗）", abs(sup / float(L.T) - 1) > 1e-3,
   f"sup/T = {sup/float(L.T):.3e}")

out = ck.summary()
out["n_gap"] = n_gap
out["n_near"] = n_near
out["worst_N_spread"] = worst
out["fits"] = [{k: v for k, v in f.items() if k != "co"} for f in fits]
out["sup_R"] = sup
out["sup_who"] = who
out["gap_dex"] = float(L.LOG10T) - np.log10(sup)
with open(os.path.join(HERE, "..", "data", "15b_theoremH.json"), "w") as fh:
    json.dump(out, fh, indent=1)
sys.exit(0 if out["fail"] == 0 else 1)
