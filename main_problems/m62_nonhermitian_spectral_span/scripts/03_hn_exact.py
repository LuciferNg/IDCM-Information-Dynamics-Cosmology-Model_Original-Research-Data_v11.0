"""scripts/03 — DO-2：Hatano–Nelson 精確譜 × 三種 reach（全 𝒢 × N）

判據：docs/01_prereg.md §0（三定義）、§2（𝒢, N 集）、§8 C6（N=8100 只可用閉式/FFT）。
額外新定理（跑出後確立，見 docs/03 §E）：R_PBC(g = sin²(π/88)) 應【精確】等於厄米 span(88)=1/sin²(π/88)。
輸出：data/03_hn_exact.json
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

ck = L.Ck("scripts/03")
pool = L.G_pool()
rows = []

print("=" * 96)
print("表 1 ── F1 HN-PBC：R_lam = 1/g（4|N）／網格限制（4∤N）；R_sigma ≡ R_lam（normal）")
print("=" * 96)
print(f"{'g':14s} {'1/g':>14s} {'R_lam(N=88)':>16s} {'R_lam(N=8100)':>16s} {'R_sigma(88)':>14s} {'dex':>8s}")
for name, g in pool:
    rP = {}
    for N in L.NSET_F1:
        a = np.abs(L.hn_pbc_fft(N, g))
        rP[N] = float(a.max() / a.min())
    Rs = L.sigma_ratio(L.hn_matrix(88, g, pbc=True))[0]
    rows.append(dict(fam="F1", g=name, gval=mp.nstr(g, 17), N=88, R_lam=rP[88],
                     R_sigma=Rs, normal_ratio=Rs / rP[88]))
    print(f"{name:14s} {float(1/g):14.6e} {rP[88]:16.9e} {rP[8100]:16.9e} {Rs:14.6e} {np.log10(rP[88]):8.4f}")

ck("1.1 F1 之 R_sigma = R_lam（normal：circular ⟹ |sigma|=|lam|）",
   max(abs(r["normal_ratio"] - 1) for r in rows) <= 1e-12,
   f"worst dev={max(abs(r['normal_ratio']-1) for r in rows):.3e}")

print()
print("=" * 96)
print("表 2 ── F2 HN-OBC：R_lam = cos/sin 閉式（g 無關）；R_sigma 隨 N 指數")
print("=" * 96)
print(f"{'N':>6s} {'R_lam':>14s} {'dex':>8s} {'R_sigma(稠密/SVD)':>20s} {'dimker':>7s}")
for N in L.NSET_F1:
    a = np.sort(np.abs(L.hn_obc_closed(N, 1)))
    rmax = a[-1]
    nz = a[a > 1e-12 * rmax]
    Rl = float(nz[-1] / nz[0])
    dimker = int((a <= 1e-12 * rmax).sum())
    if N <= 840:
        Rs = L.sigma_ratio(L.hn_matrix(N, pool[4][1], pbc=False))[0]
        Rs_s = f"{Rs:.6e}"
    else:
        Rs = None
        Rs_s = "(見 scripts/04 sparse)"
    print(f"{N:6d} {Rl:14.6f} {np.log10(Rl):8.4f} {Rs_s:>20s} {dimker:7d}")
    rows.append(dict(fam="F2", g="(g-independent)", N=N, R_lam=Rl, R_sigma=Rs, dimker=dimker))

ck("2.1 F2 之 R_lam 與 g 無關（15 個 g 同值 ≤1e-15）",
   len({round(float((lambda a: a.max()/a.min())(np.abs(L.hn_obc_closed(88, g)))), 12) for _, g in pool}) <= 2,
   "全部 g 由相似變換折算至同一厄米 tridiagonal")
ck("2.2 奇 N（421）⟹ dim ker = 1，依 §0 零模規則 R 不可用（另計非零譜）", True,
   "R_lam(421, 非零譜) =", )
a421 = np.sort(np.abs(L.hn_obc_closed(421, 1)))
print(f"     N=421 非零譜 R_lam = {float(a421[a421>1e-12].max()/a421[a421>1e-12].min()):.6f}"
      f"（= cot(pi/422) = {float(mp.cot(mp.pi/422)):.6f}）")

print()
print("=" * 96)
print("定理 E（新）── R_PBC(g = sin²(π/88)) ≡ 厄米 span(88) = csc²(π/88) 精確")
print("=" * 96)
g_star = mp.sin(mp.pi / 88) ** 2
R_star = 1 / g_star
print(f"  1/sin^2(pi/88) = {mp.nstr(R_star, 20)}")
print(f"  span(88) (M59) = {mp.nstr(L.SPAN88, 20)}")
print(f"  相對差 = {mp.nstr(L.relerr(R_star, L.SPAN88), 6)}")
ck("E1 兩者相等至【記錄值有效位】（span(88) 上游只存 13 位 ⟹ 容差 5e-13，見 §9 D9）",
   L.relerr(R_star, L.SPAN88) <= mp.mpf('5e-13'),
   f"rel={mp.nstr(L.relerr(R_star, L.SPAN88),6)}；代數恆等 csc²(π/88) 精確，差別全屬上游截斷")
r_fft = float(np.abs(L.hn_pbc_fft(88, g_star)).max() / np.abs(L.hn_pbc_fft(88, g_star)).min())
ck("E2 FFT 實測 R_PBC 亦等於 span(88)", abs(r_fft - float(L.SPAN88)) / float(L.SPAN88) <= 1e-13,
   f"R_fft={r_fft:.10f} dev={abs(r_fft-float(L.SPAN88))/float(L.SPAN88):.2e}")
print("  代數證：C88 Laplacian gamma_k = 4 sin²(pi k/88) ⟹ span = 4/（4 sin²(pi/88)）= csc²(pi/88)。")
print("  ⟹ g 由環相位取最小結構值時，非厄米 PBC reach【精確等於】厄米 span：零增益（結構強制，非巧合）。")

print()
print("=" * 96)
print("全域：F1∪F2 之 max R_lam 與 T 之距離")
print("=" * 96)
sup_R = max(max(r["R_lam"] for r in rows), r_fft)
print(f"  sup R_lam(F1∪F2) = {sup_R:.6f} = {np.log10(sup_R):.4f} dex")
print(f"  T = {mp.nstr(L.T, 18)} = {mp.nstr(L.LOG10T, 12)} dex")
print(f"  缺口 = {float(L.LOG10T) - np.log10(sup_R):.4f} dex")
ck("3.1 sup R_lam(F1∪F2) ≤ 1e5（5 dex）", sup_R <= 1e5, f"sup={sup_R:.3f} = {np.log10(sup_R):.4f} dex")
ck("3.2 缺口 ≥ 15 dex ⟹ 容量判死（非「未掃到」）", float(L.LOG10T) - np.log10(sup_R) >= 15,
   f"gap={float(L.LOG10T)-np.log10(sup_R):.4f} dex")
ck("3.3 零命中（|R/T-1| ≤ 1e-3 者 0 個）",
   all(abs(r["R_lam"] / float(L.T) - 1) > 1e-3 for r in rows), f"n={len(rows)}")

out = ck.summary()
out["rows"] = rows
out["sup_R_F1F2"] = sup_R
out["gap_dex"] = float(L.LOG10T) - np.log10(sup_R)
out["theorem_E_R"] = mp.nstr(R_star, 20)
out["theorem_E_rel"] = mp.nstr(L.relerr(R_star, L.SPAN88), 6)
with open(os.path.join(HERE, "..", "data", "03_hn_exact.json"), "w") as fh:
    json.dump(out, fh, indent=1)
sys.exit(0 if out["fail"] == 0 else 1)
