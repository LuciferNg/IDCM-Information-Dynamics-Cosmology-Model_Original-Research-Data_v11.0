"""scripts/16b — 定理 H′（修訂版）：指數逃逸機制 = 【小耦合段乘積】（幾何剖面為其特例）

修訂依據：docs/09_prereg_r3.md §7 勘誤 F4–F5（P4 被首跑否證）。
首跑發現：非互易幾何剖面（上下乘積 = 1）斜率 0.082 ⟹ 唔產生指數 ⟹ 指數需【乘積】增長；
          隨機結構耦合（含長段小耦合）R 達 6e7 ⟹ 真機制係「連續 k 個小耦合」之乘積。
本版判據：
  H-e 幾何對稱剖面：斜率 = −ln r（≤5%）
  H-f 小耦合段：ln R ≈ k·ln(1/ε)（斜率核 ≤10%）
  H-g 量化步距：相鄰候選之 R 相差 ≥ 1/ε_min = csc²(π/88) = span(88) = 784.96
      ⟹ 命中窗 0.2% 與步距 785× 相差 5 個數量級 ⟹ 結構上不可命中
  H-h k* = lnT/ln(1/ε) ∉ ℤ（ε = 1/2、1/4、1/88）
輸出：data/16b_theoremHp.json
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

ck = L.Ck("scripts/16b")


def geometric_sym(N, rinv):
    H = np.zeros((N, N))
    for n in range(N - 1):
        c = rinv ** (n + 1)
        H[n, n + 1] = c
        H[n + 1, n] = c
    return H


def weak_segment(Nc, k, eps, pad=6):
    """N = k + 2·pad 站；全耦合 1，中間 k 段 = eps（對稱）。"""
    N = k + 2 * pad
    H = np.zeros((N, N))
    for n in range(N - 1):
        c = eps if (pad <= n < pad + k) else 1.0
        H[n, n + 1] = c
        H[n + 1, n] = c
    return H


print("=" * 96)
print("§1 H-e ── 幾何【對稱】剖面：斜率 = −ln r")
print("=" * 96)
ratios = []
for r in (0.5, 0.25, 1 / 88):
    xs, ys = [], []
    for N in (6, 8, 10, 12, 16, 20):
        H = geometric_sym(N, 1 / r)
        a = np.sort(np.abs(np.linalg.eigvals(H)))
        if a[0] <= 1e-14 * a[-1]:
            continue
        xs.append(N)
        ys.append(np.log(a[-1] / a[0]))
    sl = float(np.polyfit(xs, ys, 1)[0])
    pred = -np.log(r)
    ratios.append(sl / pred)
    print(f"  r={r:.5f}  slope={sl:.6f}  −ln r={pred:.6f}  ratio={sl/pred:.6f}")
ck("H-e 幾何對稱剖面斜率 = −ln r（≤5%）", all(0.95 <= x <= 1.05 for x in ratios),
   f"range=[{min(ratios):.6f},{max(ratios):.6f}]")

print()
print("=" * 96)
print("§2 H-f ── 小耦合段：ln R ≈ k·ln(1/ε)")
print("=" * 96)
slopes = {}
for eps in (0.5, 0.25, 1 / 88):
    ks = [2, 4, 6, 8, 10, 12]
    ys = []
    for k in ks:
        H = weak_segment(None, k, eps)
        a = np.sort(np.abs(np.linalg.eigvals(H)))
        ys.append(np.log(a[-1] / a[0]))
    sl = float(np.polyfit(ks, ys, 1)[0])
    pred = -np.log(eps)
    slopes[eps] = sl / pred
    print(f"  ε={eps:.5f}  slope={sl:.6f}  ln(1/ε)={pred:.6f}  ratio={sl/pred:.6f}")
ck("H-f 小耦合段之 ln R 斜率 = ln(1/ε)（≤10%）", all(0.9 <= v <= 1.1 for v in slopes.values()),
   f"range=[{min(slopes.values()):.6f},{max(slopes.values()):.6f}]")

print()
print("=" * 96)
print("§3 H-g ── 量化步距：相鄰候選相差 ≥ csc²(π/88) = span(88)")
print("=" * 96)
step = float(1 / mp.sin(mp.pi / 88) ** 2)
window = 2e-3
print(f"  最小結構耦合 ε_min = sin²(π/88) = {float(mp.sin(mp.pi/88)**2):.6e}")
print(f"  相鄰候選之 R 步距 ≥ 1/ε_min = {step:.6f}（= csc²(π/88) = span(88) = 784.9646644424）")
print(f"  命中窗（±0.1%）寬 = {window:.1e} ⟹ 步距/窗 = {step/window:.3e}")
ck("H-g1 步距 = csc²(π/88)（與 M59 span(88) 逐位一致；≥1e−13）",
   abs(step - float(L.SPAN88)) / step <= 1e-13, f"{step:.10f}")
ck("H-g2 步距/窗 ≥ 1e5 ⟹ 結構上不可命中（差 5 個數量級）", step / window >= 1e5,
   f"{step/window:.3e}")

print()
print("=" * 96)
print("§4 H-h ── k* = lnT/ln(1/ε) ∉ ℤ；且相鄰 k 之 R 夾住 T 但不入窗")
print("=" * 96)
lnT = float(mp.log(L.T))
for eps in (0.5, 0.25, 1 / 88):
    kstar = lnT / (-np.log(eps))
    print(f"  ε={eps:.5f}：k* = {kstar:.6f}  距最近整數 = {abs(kstar - round(kstar)):.6f}")
ck("H-h1 全部 k* ∉ ℤ（>1e−3）",
   all(abs(lnT / (-np.log(e)) - round(lnT / (-np.log(e)))) > 1e-3 for e in (0.5, 0.25, 1 / 88)),
   "見上表")

eps = 1 / 88
for k in (10, 11):
    H = weak_segment(None, k, eps)
    a = np.sort(np.abs(np.linalg.eigvals(H)))
    R = float(a[-1] / a[0])
    print(f"  ε=1/88 k={k}：R = {R:.6e}  R/T = {R/float(L.T):.6e}  dev = {abs(R/float(L.T)-1)*100:.2f}%")
    if k == 10:
        R10 = R
    else:
        R11 = R
ck("H-h2 k=10 與 k=11 夾住 T（R10 < T < R11）", R10 < float(L.T) < R11,
   f"{R10:.3e} < {float(L.T):.3e} < {R11:.3e}")
ck("H-h3 兩者皆不入 0.1% 窗（dev 36% 與 470%）",
   abs(R10 / float(L.T) - 1) > 1e-3 and abs(R11 / float(L.T) - 1) > 1e-3,
   f"dev10={abs(R10/float(L.T)-1)*100:.1f}% dev11={abs(R11/float(L.T)-1)*100:.1f}%")
ck("H-h4 R11/R10 ≈ 1/ε = 88（量化步距之直接見證）", abs(R11 / R10 / 88 - 1) <= 0.05,
   f"ratio={R11/R10:.3f}")

print()
print("=" * 96)
print("§5 判")
print("=" * 96)
print("  指數逃逸機制 = 連續 k 個小耦合之乘積（幾何剖面係其 k=N 特例）。")
print("  ⟹ reach 譜按 ≥ csc²(π/88) = span(88) 之倍數跳動；0.1% 窗結構上不可達。")
print("  ⟹ R62-e 判閉；R1 之「容量死」須降級為「整數／量化窗死」（docs/10）。")

out = ck.summary()
out["geometric_ratios"] = ratios
out["segment_ratios"] = {str(k): v for k, v in slopes.items()}
out["step"] = step
out["step_over_window"] = step / window
out["R10"] = R10
out["R11"] = R11
with open(os.path.join(HERE, "..", "data", "16b_theoremHp.json"), "w") as fh:
    json.dump(out, fh, indent=1)
sys.exit(0 if out["fail"] == 0 else 1)
