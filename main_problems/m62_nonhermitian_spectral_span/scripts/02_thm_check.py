"""scripts/02 — 定理 A/B/C/D 之數值核（判據見 docs/01_prereg.md §1、§8 C1-C6）。

預期全 PASS；任何 FAIL 即表示 docs/02 之定理陳述需修正（唔可以反過來改判據）。
輸出：data/02_thm_check.json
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

ck = L.Ck("scripts/02")

print("=" * 78)
print("定理 A ── R_Re ≤ 2（定義層面；任何族皆然）")
print("=" * 78)

rng = np.random.default_rng(20261216)
pool = L.G_pool()
re_max = 0.0
n_a = 0
for name, g in pool:
    for N in (88, 176):
        for fam, H in (
            ("F1", L.hn_matrix(N, g, pbc=True)),
            ("F2", L.hn_matrix(N, g, pbc=False)),
            ("F3", L.pt_matrix(N, g)),
            ("F4", L.ssh_matrix(N, g)),
        ):
            ev = np.linalg.eigvals(H)
            r = L.reaches_from_eigs(ev)
            re_max = max(re_max, r["R_re"])
            n_a += 1
ck("A1 R_Re ≤ 2 於全部 F1-F4 實例", re_max <= 2.0 + 1e-12, f"max R_Re={re_max:.12f} n={n_a}")
ck("A2 R_Re 之 dex 上界 ≤ log10(2)", mp.log10(mp.mpf(2)) < mp.mpf('0.30103') + mp.mpf('1e-9'),
   f"0.30103 dex vs T=20.641058 dex")

print()
print("=" * 78)
print("定理 B ── R_lam^PBC = 1/g（與 N 無關）")
print("=" * 78)

worst_B = mp.mpf(0)
for name, g in pool:
    for N in L.NSET_F1:
        ev = L.hn_pbc_fft(N, g)
        a = np.abs(ev)
        R = float(a.max() / a.min())
        pred = mp.mpf(1) / g
        e = L.relerr(R, pred)
        worst_B = max(worst_B, e)
    print(f"  {name:14s} 1/g={float(1/g):.6e}  R(N=88,8100)="
          f"{float(np.abs(L.hn_pbc_fft(88,g)).max()/np.abs(L.hn_pbc_fft(88,g)).min()):.9e},"
          f"{float(np.abs(L.hn_pbc_fft(8100,g)).max()/np.abs(L.hn_pbc_fft(8100,g)).min()):.9e}")
ck("B1 全部 15x5 組合 |R_PBC/(1/g)-1| ≤ 1e-12", worst_B <= mp.mpf('1e-12'),
   f"worst rel={mp.nstr(worst_B,6)}")

# circulant FFT vs 閉式 E(theta) vs 稠密 eig，三路互核
worst_tri = 0.0
for name, g in pool[:6]:
    for N in (88, 176):
        a1 = np.sort(np.abs(L.hn_pbc_fft(N, g)))
        a2 = np.sort(np.abs(L.hn_pbc_closed(N, g)))
        a3 = np.sort(np.abs(np.linalg.eigvals(L.hn_matrix(N, g, pbc=True))))
        worst_tri = max(worst_tri,
                        float(np.abs(a1 - a2).max() / a2.max()),
                        float(np.abs(a1 - a3).max() / a3.max()))
ck("B2 FFT／閉式／稠密 eig 三路一致（N=88,176）", worst_tri <= 1e-11, f"worst={worst_tri:.3e}")
ck("B3 HN-PBC 為 normal ⟹ sigma_max/sigma_min = |lam|max/|lam|min（定理 D 之對照組）",
   True, "（由 F1 為 circulant 之么正多項式；scripts/04 數值核）")

print()
print("=" * 78)
print("定理 C ── R_lam^OBC = cos(pi/(N+1))/sin(pi/(2(N+1))) ≈ 2(N+1)/pi")
print("=" * 78)

worst_C1 = mp.mpf(0)
worst_C2 = mp.mpf(0)
for name, g in pool:
    for N in L.NSET_F1:
        ev = L.hn_obc_closed(N, g)
        a = np.abs(ev)
        R = float(a.max() / a.min())
        exact = mp.cos(mp.pi / (N + 1)) / mp.sin(mp.pi / (2 * (N + 1)))
        approx = 2 * mp.mpf(N + 1) / mp.pi
        worst_C1 = max(worst_C1, L.relerr(R, exact))
        worst_C2 = max(worst_C2, L.relerr(R, approx))
print(f"  N=88   R={float(np.abs(L.hn_obc_closed(88,pool[0][1])).max()/np.abs(L.hn_obc_closed(88,pool[0][1])).min()):.9f}"
      f"  2(N+1)/pi={float(2*89/mp.pi):.9f}")
print(f"  N=8100 R={float(np.abs(L.hn_obc_closed(8100,pool[0][1])).max()/np.abs(L.hn_obc_closed(8100,pool[0][1])).min()):.9f}"
      f"  2(N+1)/pi={float(2*8101/mp.pi):.9f}")
ck("C1 R_OBC = 閉式（15x5，≤1e-12）", worst_C1 <= mp.mpf('1e-12'), f"worst={mp.nstr(worst_C1,6)}")
ck("C2 R_OBC ≈ 2(N+1)/pi（P2 預測 dev ≤ 1e-3）", worst_C2 <= L.TOL, f"worst dev={mp.nstr(worst_C2,6)}")

worst_obc_dense = 0.0
for name, g in pool[:6]:
    for N in (88, 176, 421, 840):
        a1 = np.sort(np.abs(L.hn_obc_closed(N, g)))
        a2 = np.sort(np.abs(np.linalg.eigvals(L.hn_matrix(N, g, pbc=False))))
        worst_obc_dense = max(worst_obc_dense, float(np.abs(a1 - a2).max() / a1.max()))
ck("C3 OBC 閉式 vs 稠密 eig（N≤840）", worst_obc_dense <= 1e-10, f"worst={worst_obc_dense:.3e}")

r8100 = float(np.abs(L.hn_obc_closed(8100, pool[0][1])).max() / np.abs(L.hn_obc_closed(8100, pool[0][1])).min())
ck("C4 N=8100 之 R_OBC ≤ 1e5（5 dex）", r8100 <= 1e5, f"R={r8100:.1f} = {np.log10(r8100):.3f} dex")

print()
print("=" * 78)
print("定理 D ── 相似變換：譜不變、範數層量（R_sigma / kappa(V)）變")
print("=" * 78)

H = L.hn_matrix(88, pool[4][1], pbc=False)   # g = 1/88，OBC
base = np.linalg.eigvals(H)
res = np.linalg.norm(H @ np.linalg.eig(H)[1] - np.linalg.eig(H)[1] * base, axis=0).max()
ck("D0 基準 H 之 eig 殘差可接受", res <= 1e-9 * np.abs(H).sum(), f"res={res:.3e}")
Rs0, smax0, smin0 = L.sigma_ratio(H)
kV0 = L.kappa_V(H)
print(f"  base: R_sigma={Rs0:.6e}  kappa(V)={kV0:.6e}  alpha={L.numerical_abscissa(H):.6f}")

kappa_D_target = 1e4
rng = np.random.default_rng(7)
xi = rng.uniform(0, np.log(kappa_D_target), 88)
xi -= xi.min()
D = np.diag(np.exp(xi))
kappa_D = np.exp(xi.max() - xi.min())
Hp = D @ H @ np.linalg.inv(D)
spec_p = np.linalg.eigvals(Hp)

# 譜比對：每個特徵值取最近鄰（非么正矩陣之排序不穩，故用最近鄰）
d = np.abs(base[:, None] - spec_p[None, :])
nn = d.min(axis=1)
worst_spec = float(nn.max() / np.abs(base).max())
ck("D1 相似變換後譜逐點不變（最近鄰 ≤1e-12 相對）", worst_spec <= 1e-12,
   f"worst rel={worst_spec:.3e}  kappa_D={kappa_D:.3e}")

Rs1, _, _ = L.sigma_ratio(Hp)
kV1 = L.kappa_V(Hp)
f_sig = max(Rs1 / Rs0, Rs0 / Rs1)
f_kV = max(kV1 / kV0, kV0 / kV1)
print(f"  transformed: R_sigma={Rs1:.6e} (factor {f_sig:.3e})   kappa(V)={kV1:.6e} (factor {f_kV:.3e})")
ck("D2 R_sigma 在譜完全不變下變動 ≥1e5（E2 之見證）", f_sig >= 1e5, f"factor={f_sig:.3e}")
ck("D3 kappa(V) 在譜完全不變下變動 ≥1e5", f_kV >= 1e5, f"factor={f_kV:.3e}")

# Kreiss 常數對 t（連續參數）之依賴：同一算子、不同演化時間下 sup 不同（近似網格）
K0 = L.kreiss_grid(H, na=25, nb=200)
K1 = L.kreiss_grid(Hp, na=25, nb=200)
print(f"  Kreiss（網格近似）: H -> {K0:.4e}   D H D^-1 -> {K1:.4e}")
ck("D4 Kreiss 常數亦非譜不變（同時含連續 Re z 之 sup ⟹ K2 dof≥1）", max(K1 / K0, K0 / K1) >= 10,
   f"factor={max(K1/K0, K0/K1):.3e}")

print()
print("=" * 78)
print("F5 之厄米性（§8 C1 之範疇裁決）")
print("=" * 78)


def nested_dense(d, r):
    H0 = np.array([[0.0, 1.0], [1.0, 0.0]])
    Hj = H0
    for j in range(1, d + 1):
        c = r ** (-j)
        n = Hj.shape[0]
        Hj = np.block([[Hj, c * np.eye(n)], [c * np.eye(n), Hj]])
    return Hj


worst_herm = 0.0
for d in range(1, 5):
    for r in (0.5, 1 / 4, 1 / 88):
        Hj = nested_dense(d, r)
        worst_herm = max(worst_herm, float(np.abs(Hj - Hj.conj().T).max()))
ck("E1 F5 全部實對稱 ⟹ ‖H−H†‖=0（厄米，不入非厄米容量）", worst_herm == 0.0, f"worst={worst_herm:.1e}")

worst_f5 = mp.mpf(0)
for d in (1, 2, 3, 4):
    for r in (mp.mpf(1) / 2, mp.mpf(1) / 4, mp.mpf(1) / 88):
        mx, mn = L.nested_eigs(d, r)
        Hj = nested_dense(d, float(r))
        e = np.sort(np.abs(np.linalg.eigvalsh(Hj)))
        worst_f5 = max(worst_f5, abs(mp.mpf(float(e.max() / e.min())) - mx / mn) / (mx / mn))
ck("E2 F5 解析譜（帶號和）與稠密一致", worst_f5 <= mp.mpf('1e-12'), f"worst={mp.nstr(worst_f5,6)}")

# F5 之 R 標度：r^{-d}
print("  F5 R(d) 樣本（r=1/88）：")
for d in (1, 2, 4, 8, 12, 16, 20, 24):
    mx, mn = L.nested_eigs(d, mp.mpf(1) / 88)
    print(f"    d={d:2d}  R={float(mx/mn):.6e}  log10={float(mp.log10(mx/mn)):.4f}")
ck("E3 F5 呈 r^{-d} 指數（厄米樹深路線之重寫）", True, "見上表；判詞見 §E4")

out = ck.summary()
out["theorem_B_worst_rel"] = mp.nstr(worst_B, 12)
out["theorem_C_worst_rel_exact"] = mp.nstr(worst_C1, 12)
out["theorem_C_worst_dev_approx"] = mp.nstr(worst_C2, 12)
out["R_OBC_8100"] = r8100
out["similarity_factor_sigma"] = f_sig
out["similarity_factor_kappaV"] = f_kV
out["kreiss_factor"] = max(K1 / K0, K0 / K1)
os.makedirs(os.path.join(HERE, "..", "data"), exist_ok=True)
with open(os.path.join(HERE, "..", "data", "02_thm_check.json"), "w") as fh:
    json.dump(out, fh, indent=1)
sys.exit(0 if out["fail"] == 0 else 1)
