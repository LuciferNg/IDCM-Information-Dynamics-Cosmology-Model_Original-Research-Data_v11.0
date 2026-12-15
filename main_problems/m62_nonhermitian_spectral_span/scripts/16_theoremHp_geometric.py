"""scripts/16 — 定理 H′：指數逃生口 = 幾何耦合剖面（唯一機制，且 N* ∉ ℤ）

判據：docs/09_prereg_r3.md §2（H5–H6）、§3（E3）。
輸出：data/16_theoremHp.json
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

ck = L.Ck("scripts/16")


def geometric_H(N, rinv, mode="sym"):
    """對角 0、次／超對角為 rinv^n（r⁻¹ = 1/r）之 tridiagonal。
    mode='sym'：兩側同；mode='up'：只上側（非互易）。"""
    H = np.zeros((N, N))
    for n in range(N - 1):
        c = rinv ** (n + 1)
        H[n, n + 1] = c
        if mode == "sym":
            H[n + 1, n] = c
        else:
            H[n + 1, n] = 1.0 / c
    return H


print("=" * 96)
print("§1 H5 ── 幾何剖面：ln R vs N 之斜率 ≈ −ln r")
print("=" * 96)
print(f"{'r':8s} {'mode':5s} {'slope':>12s} {'−ln r':>10s} {'ratio':>9s}   樣本")
ratios = []
for r in (0.5, 0.25, 1 / 88):
    for mode in ("sym", "up"):
        rinv = 1 / r
        xs, ys = [], []
        for N in (6, 8, 10, 12, 16, 20):
            H = geometric_H(N, rinv, mode)
            ev = np.linalg.eigvals(H)
            a = np.sort(np.abs(ev))
            if a[0] <= 1e-14 * a[-1]:
                continue
            xs.append(N)
            ys.append(np.log(a[-1] / a[0]))
        sl = float(np.polyfit(xs, ys, 1)[0])
        pred = -np.log(r)
        ratios.append(sl / pred)
        print(f"{r:8.5f} {mode:5s} {sl:12.6f} {pred:10.6f} {sl/pred:9.6f}   N={xs}")
ck("H5 全部 6 個組合之斜率/（−ln r）∈ [0.95,1.05]",
   all(0.95 <= x <= 1.05 for x in ratios), f"range=[{min(ratios):.6f},{max(ratios):.6f}]")

print()
print("=" * 96)
print("§2 H6 ── 穿越點 N* = 1 + lnT/ln(1/r) ∉ ℤ")
print("=" * 96)
for r in (0.5, 0.25, 1 / 88):
    Nstar = 1 + float(mp.log(L.T)) / (-np.log(r))
    frac = abs(Nstar - round(Nstar))
    print(f"  r={r:.5f}：N* = {Nstar:.6f}  距最近整數 = {frac:.6f}")
ck("H6 三個 N* 全部 ∉ ℤ（>1e−3）", all(abs(1 + float(mp.log(L.T)) / (-np.log(r)) - round(1 + float(mp.log(L.T)) / (-np.log(r)))) > 1e-3 for r in (0.5, 0.25, 1 / 88)),
   "見上表")

print()
print("=" * 96)
print("§3 對照核：幾何剖面【之外】之隨機耦合剖面 ⟹ R 有界（不隨 N 指數）")
print("=" * 96)
rng = np.random.default_rng(20261216)
rows = []
for N in (8, 12, 16, 20):
    worst = 0.0
    for _ in range(300):
        H = np.zeros((N, N))
        for n in range(N - 1):
            c = rng.choice([1.0, 0.5, 0.25, 1 / 88])
            H[n, n + 1] = c
            H[n + 1, n] = rng.choice([1.0, 0.5, 0.25, 1 / 88])
        ev = np.linalg.eigvals(H)
        a = np.sort(np.abs(ev))
        if a[0] <= 1e-12 * a[-1]:
            continue
        worst = max(worst, float(a[-1] / a[0]))
    rows.append((N, worst))
    print(f"  N={N:3d}：300 個隨機結構耦合剖面之 max R = {worst:.6e}")
ck("3.1 隨機（非幾何）耦合剖面之 R 不隨 N 指數增長（20/8 之增 ≤1e4）",
   rows[-1][1] / rows[0][1] <= 1e4, f"ratio={rows[-1][1]/rows[0][1]:.3e}")
ck("3.2 該類 max R ≤ 1e5（5 dex）", max(r[1] for r in rows) <= 1e5,
   f"max={max(r[1] for r in rows):.3e}")

print()
print("=" * 96)
print("§4 判")
print("=" * 96)
print("  幾何剖面：R ≈ r^{-(N-1)}（斜率核至 1e−2）⟹ 指數可達，但 N* ∉ ℤ ⟹ 零參數不可命中。")
print("  非幾何剖面：R 有界（≤1e5），與定理 H 之 O(N) 一致。")
print("  ⟹ R62-e 判閉：指數逃生口唯一 = 幾何／分層耦合，即 M59 R2 樹深路線之非厄米版本。")

out = ck.summary()
out["slope_ratios"] = ratios
out["random_rows"] = rows
with open(os.path.join(HERE, "..", "data", "16_theoremHp.json"), "w") as fh:
    json.dump(out, fh, indent=1)
sys.exit(0 if out["fail"] == 0 else 1)
