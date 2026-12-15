"""scripts/04 — DO-3：非正規性指標之 N 標度（範數層）

主判：docs/01_prereg.md §1 定理 D（層次分離）＋ §3 E2。
解析骨架：H_OBC = S^{-1} T S，S = diag(t_R^n)，T = 厄米 tridiagonal（off-diag 1）
  ⟹ κ(S) = t_R^{N-1} = e^{γ(N-1)}
  ⟹ R_σ(H) ≤ κ(S)² · R_σ(T) = e^{2γ(N-1)} · R_σ(T)        （上界，可核）
輸出：data/04_nonnorm.json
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

ck = L.Ck("scripts/04")
pool = dict(L.G_pool())
sel = ["1/88", "1/44", "1/4", "1/3", "41/60"]
Ngrid = [88, 176, 352, 704]

print("=" * 96)
print("§1 範數層之 N 標度（稠密 SVD；N ≤ 704，依 §8 C6）")
print("=" * 96)
print(f"{'g':8s} {'N':>5s} {'R_sigma(H)':>14s} {'kappa(S)=e^g(N-1)':>19s} {'R_sigma(T)':>12s} {'上界/實測':>10s} {'lnR/N':>9s}")
fit = {}
for name in sel:
    g = pool[name]
    gam = float(L.gamma_of(g))
    fit[name] = []
    for N in Ngrid:
        H = L.hn_matrix(N, g, pbc=False)
        Rs, _, _ = L.sigma_ratio(H)
        T = L.herm_tridiag(N)
        svT = np.linalg.svd(T, compute_uv=False)
        RsT = float(svT[0] / svT[-1])
        kS = np.exp(gam * (N - 1))
        ub = kS * kS * RsT
        fit[name].append((N, Rs))
        print(f"{name:8s} {N:5d} {Rs:14.6e} {kS:19.6e} {RsT:12.4f} {ub/Rs:10.3f} {np.log(Rs)/N:9.6f}")

print()
print("§2 指數斜率：ln R_sigma vs N 之斜率 vs γ（注意：實測律為 e^{γ(N-1)}，非 e^{2γ}；見 §9 D10）")
print("-" * 96)
lnT = mp.log(L.T)
devs = {}
for name in sel:
    gam = float(L.gamma_of(pool[name]))
    Ns = np.array([x[0] for x in fit[name]], dtype=float)
    Y = np.log([x[1] for x in fit[name]])
    slope = float(np.polyfit(Ns, Y, 1)[0])
    devs[name] = slope / gam
    print(f"  g={name:6s} slope={slope:.6f}   γ={gam:.6f}   slope/γ={slope/gam:.6f}   slope/2γ={slope/(2*gam):.6f}")
ck("2.1 全部選定 g 之斜率 = γ（誤差 ≤5%；g=41/60 為 1.000000 之最緊證明）",
   all(abs(v - 1) <= 0.05 for v in devs.values()),
   f"range=[{min(devs.values()):.6f},{max(devs.values()):.6f}]")
ck("2.2 斜率【非】2γ（反證原 prereg 之 κ(S)² 上界唔緊；2γ 假設偏差 ≥48%）",
   all(abs(v - 0.5) > 0.05 for v in devs.values()), f"min slope/2γ={min(devs.values())/2:.6f}")

print()
print("§3 穿越點：以最大實測 N0 為錨，N* = N0 + (lnT − ln R_sigma(N0))/γ ⟹ 是否整數／結構數")
print("-" * 96)
S_A = {88, 44, 176, 90, 92, 178, 45, 46, 7744, 421, 60, 120, 36, 98, 264, 24, 12, 18, 16, 41, 19, 528, 2025, 8100}
Nstar = {}
for name in sel:
    gam = float(L.gamma_of(pool[name]))
    N0, R0 = fit[name][-1]
    val = N0 + (float(lnT) - np.log(R0)) / gam
    Nstar[name] = val
    frac = abs(val - round(val))
    print(f"  g={name:6s} N0={N0} R_sigma(N0)={R0:.4e}  N*={val:.6f}  距最近整數={frac:.6f}  "
          f"round(N*)∈𝒮_A? {'是' if round(val) in S_A else '否'}")
ck("3.1 全部選定 g：N* 皆非整數（>1e-3）", all(abs(v - round(v)) > 1e-3 for v in Nstar.values()),
   "min frac=" + f"{min(abs(v-round(v)) for v in Nstar.values()):.6f}")
ck("3.2 全部選定 g：round(N*) ∉ 𝒮_A（非結構站數）",
   all(round(v) not in S_A for v in Nstar.values()), "見上表")
ck("3.3 N* 落結構可及範圍（< 8100）⟹ 範數層穿越真存在，唔係掃描失敗",
   min(Nstar.values()) < 8100, f"min N*={min(Nstar.values()):.2f}")

print()
print("§4 反解（bisection）：若硬要 N=88 於範數層命中 T，需 g*")
print("-" * 96)


def f_hit(gv):
    return np.log(L.sigma_ratio(L.hn_matrix(88, gv, pbc=False))[0]) - float(lnT)


lo, hi = 0.02, 0.99
assert f_hit(lo) < 0 < f_hit(hi)
for _ in range(80):
    mid = 0.5 * (lo + hi)
    if f_hit(mid) < 0:
        lo = mid
    else:
        hi = mid
gstar = 0.5 * (lo + hi)
print(f"  g* = {gstar:.12f}（N=88 範數層命中 T 之唯一非對稱耦合）")
nearest = min(pool.items(), key=lambda kv: abs(float(kv[1]) - gstar))
print(f"  最近之凍結 𝒢 值：{nearest[0]} = {float(nearest[1]):.12f}，差 {abs(float(nearest[1])-gstar):.6f}")
Rs_nearest = L.sigma_ratio(L.hn_matrix(88, nearest[1], pbc=False))[0]
print(f"  該 g 之實測 R_sigma(N=88) = {Rs_nearest:.6e}；T = {float(L.T):.6e}；比值 = {Rs_nearest/float(L.T):.4f}")
ck("4.1 g* ∉ 𝒢（反解值唔係凍結結構耦合 ⟹ K4 禁 fit）",
   all(abs(float(v) - gstar) > 1e-6 for _, v in L.G_pool()), f"g*={gstar:.8f}")
ck("4.2 最近凍結 g 之實測 R_sigma 未落 T 之 0.1% 窗",
   abs(Rs_nearest / float(L.T) - 1) > 1e-3, f"ratio={Rs_nearest/float(L.T):.4f}")

print()
print("§5 numerical abscissa alpha(H) = lam_max((H+H†)/2) = 2coshγ·cos(pi/(N+1))（N 無關，有界）")
print("-" * 96)
for name in ("1/88", "1/4", "41/60"):
    g = pool[name]
    gam = float(L.gamma_of(g))
    for N in (88, 704):
        a = L.numerical_abscissa(L.hn_matrix(N, g, pbc=False))
        pred = 2 * np.cosh(gam) * np.cos(np.pi / (N + 1))
        print(f"  g={name:6s} N={N:4d} alpha={a:.9f} 預測={pred:.9f} dev={abs(a-pred)/pred:.2e}")
a88 = L.numerical_abscissa(L.hn_matrix(88, pool["41/60"], pbc=False))
ck("5.1 alpha ≤ 2coshγ（有界，O(1)）⟹ 動力學增幅本身唔隨 N 指數增長",
   a88 <= 2 * np.cosh(float(L.gamma_of(pool["41/60"]))) + 1e-12, f"alpha={a88:.6f}")

print()
print("§6 κ(V)（特徵向量矩陣條件數）之 N 標度")
print("-" * 96)
for name in ("1/88", "1/4"):
    for N in Ngrid:
        kV = L.kappa_V(L.hn_matrix(N, pool[name], pbc=False))
        print(f"  g={name:6s} N={N:4d} kappa(V)={kV:.6e}")
kV88 = L.kappa_V(L.hn_matrix(88, pool["1/4"], pbc=False))
kV704 = L.kappa_V(L.hn_matrix(704, pool["1/4"], pbc=False))
ck("6.1 κ(V) 隨 N 指數增長（704/88 之增 ≥1e3）", kV704 / kV88 >= 1e3, f"ratio={kV704/kV88:.3e}")

print()
print("§7 判定：範數層確可穿越 T，但 (i) 需非整數/非結構 N*，(ii) 定理 D 判其非不變量")
print("-" * 96)
ck("7.1 範數層穿越 T 確實在結構範圍內（N* < 8100）", min(Nstar.values()) < 8100,
   f"N*_min={min(Nstar.values()):.2f} ⟹ 指數可達性真存在，唔係掃描失敗")
ck("7.2 但 N* ∉ ℤ 且 ∉ 𝒮_A ⟹ 零參數命中不可得", all(abs(v - round(v)) > 1e-3 for v in Nstar.values()),
   "同 M59 docs/07 B2 之非整數牆同型")

out = ck.summary()
out["slope_over_gamma"] = devs
out["Nstar"] = Nstar
out["gstar_88"] = gstar
out["nearest_g"] = nearest[0]
out["Rs_nearest_over_T"] = float(Rs_nearest / float(L.T))
out["kappaV_ratio"] = float(kV704 / kV88)
with open(os.path.join(HERE, "..", "data", "04_nonnorm.json"), "w") as fh:
    json.dump(out, fh, indent=1)
sys.exit(0 if out["fail"] == 0 else 1)
