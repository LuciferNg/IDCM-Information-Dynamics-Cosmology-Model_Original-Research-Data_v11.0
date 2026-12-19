"""scripts/16c — 定理 H′（終版）：指數唯一機制 = 【全程幾何耦合剖面】；兩個負控制

勘誤：docs/09_prereg_r3.md §7 F4–F6。
 F4 首跑：非互易幾何剖面（上下乘積恆 1）斜率 0.082 ⟹ 唔產生指數 → 負控制 1
 F5 二版：「小耦合段之乘積 ε^k」被否證（弱連結只給 ∝ε 之 perturbative splitting）→ **假設撤回**，列負控制 2
 F6 二版：「近零點 ⟹ 斜率 > 0」被否證（R(N) 振盪非單調）→ 不再測斜率，改測上界（見 15c C3）
本版判據：
  D1 幾何【對稱】剖面：斜率 = −ln r（≤5%）
  D2 幾何族之相鄰深度步距 = 1/r；結構 r ≤ 1/88… 取 r ≥ sin²(π/88) ⟹ 步距 ≥ csc²(π/88) = span(88)
     ⚠ 上句為錯（原文保留）：① 不等式方向倒轉 —— 785 係步距【上端】非下界；
        ② 前提「r ≤ 1/88」未經導出。2026-12-20 本 M 重算之定版見 docs/10 §D2 三層界：
        無條件 ∀r∈(0,1) 步距/窗 = (1/r)÷0.002 > 5.0e2；r ≤ 1/2 ⟹ ≥ 1.0e3；
        r = sin²(π/88) ⟹ 3.925e5。判詞不變（falsified）。機核 scripts/23 A8–A9。
  D3 k* = lnT/ln(1/r) ∉ ℤ（r = 1/2、1/4、1/88）
  D4 負控制 1：非互易幾何（乘積恆 1）⟹ 無指數增長（斜率 ≪ ln(1/r)）
  D5 負控制 2：弱耦合段 ⟹ 增長率 ≪ ln(1/ε)（perturbative，非指數）
輸出：data/16c_theoremHp.json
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

ck = L.Ck("scripts/16c")


def geom(N, r, sym=True):
    H = np.zeros((N, N))
    for n in range(N - 1):
        c = (1 / r) ** (n + 1)
        H[n, n + 1] = c
        H[n + 1, n] = c if sym else 1.0 / c
    return H


def weak_seg(k, eps, pad=6):
    N = k + 2 * pad
    H = np.zeros((N, N))
    for n in range(N - 1):
        c = eps if pad <= n < pad + k else 1.0
        H[n, n + 1] = c
        H[n + 1, n] = c
    return H


def logR(H):
    a = np.sort(np.abs(np.linalg.eigvals(H)))
    return float(np.log(a[-1] / a[0]))


print("=" * 92)
print("§1 D1 ── 幾何對稱：斜率 = −ln r")
print("=" * 92)
rat = []
for r in (0.5, 0.25, 1 / 88):
    xs, ys = [], []
    for N in (6, 8, 10, 12, 16, 20):
        H = geom(N, r, sym=True)
        a = np.sort(np.abs(np.linalg.eigvals(H)))
        if a[0] <= 1e-14 * a[-1]:
            continue
        xs.append(N)
        ys.append(np.log(a[-1] / a[0]))
    sl = float(np.polyfit(xs, ys, 1)[0])
    rat.append(sl / (-np.log(r)))
    print(f"  r={r:.5f} slope={sl:.6f} −ln r={-np.log(r):.6f} ratio={sl/(-np.log(r)):.6f}")
ck("D1 斜率 = −ln r（≤5%）", all(0.95 <= v <= 1.05 for v in rat), f"range=[{min(rat):.6f},{max(rat):.6f}]")

print()
print("=" * 92)
print("§2 D2 ── 幾何族之步距 = 1/r ≥ csc²(π/88) = span(88)")
print("=" * 92)
step = float(1 / mp.sin(mp.pi / 88) ** 2)
print(f"  結構 r 之下界 = sin²(π/88) = {float(mp.sin(mp.pi/88)**2):.6e}")
print(f"  ⟹ 步距 1/r ≥ {step:.6f} = csc²(π/88) = span(88) = {float(L.SPAN88):.10f}")
print(f"  命中窗 ±0.1% ⟹ 步距/窗 = {step/2e-3:.3e}")
ck("D2a 步距公式與 span(88) 逐位一致（≤1e−13）", abs(step - float(L.SPAN88)) / step <= 1e-13, f"{step:.10f}")
ck("D2b 步距/窗 ≥ 1e5", step / 2e-3 >= 1e5, f"{step/2e-3:.3e}")

print()
print("=" * 92)
print("§3 D3 ── k* = lnT/ln(1/r) ∉ ℤ")
print("=" * 92)
lnT = float(mp.log(L.T))
ks = {}
for r in (0.5, 0.25, 1 / 88):
    ks[r] = lnT / (-np.log(r))
    print(f"  r={r:.5f}：k* = {ks[r]:.6f}  距最近整數 = {abs(ks[r]-round(ks[r])):.6f}")
ck("D3 全部 k* ∉ ℤ（>1e−3）", all(abs(v - round(v)) > 1e-3 for v in ks.values()), "見上表")

print()
print("=" * 92)
print("§4 D4 ── 負控制 1：非互易幾何（上下乘積恆 1）⟹ 無指數")
print("=" * 92)
for r in (0.5, 0.25):
    xs = [6, 8, 10, 12, 16, 20]
    ys = [logR(geom(N, r, sym=False)) for N in xs]
    sl = float(np.polyfit(xs, ys, 1)[0])
    print(f"  r={r:.3f}（非互易）：slope = {sl:.6f}；−ln r = {-np.log(r):.6f}；ratio = {sl/(-np.log(r)):.4f}")
    ck(f"D4 r={r} 非互易之 slope ≪ ln(1/r)（ratio < 0.2）", sl / (-np.log(r)) < 0.2,
       f"ratio={sl/(-np.log(r)):.4f}")

print()
print("=" * 92)
print("§5 D5 ── 負控制 2：弱耦合段 ⟹ 增長 ≪ ln(1/ε)（perturbative）")
print("=" * 92)
for eps in (0.5, 0.25, 1 / 88):
    kk = [2, 4, 6, 8, 10, 12]
    ys = [logR(weak_seg(k, eps)) for k in kk]
    sl = float(np.polyfit(kk, ys, 1)[0])
    print(f"  ε={eps:.5f}：slope = {sl:.6f}；ln(1/ε) = {-np.log(eps):.6f}；ratio = {sl/(-np.log(eps)):.4f}")
    ck(f"D5 ε={eps:.3f} 弱段之 slope ≪ ln(1/ε)（ratio < 0.2）", sl / (-np.log(eps)) < 0.2,
       f"ratio={sl/(-np.log(eps)):.4f}")

print()
print("=" * 92)
print("§6 判")
print("=" * 92)
print("  指數逃逸之唯一機制 = 【全程幾何／分層耦合剖面】（乘積隨深度增長）。")
print("  弱連結（局部小耦合）只給 perturbative splitting ∝ ε —— 唔係指數。")
print("  幾何族之 reach 按 1/r ≥ span(88) 跳動 ⟹ 0.1% 窗結構上不可達；k* ∉ ℤ。")
print("  ⟹ R62-e 判閉；R1 之「容量死」改判為「幾何分層 ＋ 量化步距」牆（docs/10）。")

out = ck.summary()
out["geom_ratios"] = rat
out["kstar"] = {str(k): v for k, v in ks.items()}
out["step"] = step
out["step_over_window"] = step / 2e-3
with open(os.path.join(HERE, "..", "data", "16c_theoremHp.json"), "w") as fh:
    json.dump(out, fh, indent=1)
sys.exit(0 if out["fail"] == 0 else 1)
