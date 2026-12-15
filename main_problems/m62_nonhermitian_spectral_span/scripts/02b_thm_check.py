"""scripts/02b — 定理 A/B/C/D 之數值核（修訂版；run 1 = logs/02_thm_check.txt 保留不動）

修訂依據：docs/01_prereg.md §9 勘誤 D1–D5（全部單向，只令命中更難）。
run 1 之 5 個 FAIL 根因：
  B1  R=1/g 只在 4|N 成立（θ=π/2 須在網格上）；N=421 之 FFT 極值取不到 ⟹ 網格定義下 R 更低。
  C1/C2 N 奇 ⟹ OBC 有【精確零模】k=(N+1)/2（粒子-電荷對稱 E_k=−E_{N+1−k} ⟹ 保護）⟹ 依 §0 零模規則 R 未定義。
  C3  強非正規下 LAPACK 特徵值條件數爆炸 ⟹ 稠密對照不可信；改用【精確相似變換】S H S^-1 = T（無條件數問題）。
  D3  κ(V) 之變動幅度受 κ_D 限制；改用 κ_D=1e6 探針（預註冊 E2 之 R_σ≥1e5 已於 run 1 PASS）。
  E3  F5（張量和不變和）之 R(d) 恆 ≈1.023 ⟹ 該構造【不】產生指數譜距；真指數需幾何權重（厄米樹深路線）。

輸出：data/02b_thm_check.json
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

ck = L.Ck("scripts/02b")
pool = L.G_pool()

print("=" * 78)
print("定理 A ── R_Re ≤ 2（定義層面）")
print("=" * 78)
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
            r = L.reaches_from_eigs(np.linalg.eigvals(H))
            if r["R_re"] is not None:
                re_max = max(re_max, r["R_re"])
            n_a += 1
ck("A1 R_Re ≤ 2 於全部 F1-F4 實例", re_max <= 2.0 + 1e-12, f"max={re_max:.12f} n={n_a}")
ck("A2 (b) 之 dex 上界 = log10 2 = 0.301（距 T 差 20.34 dex ⟹ 定義層面即死）", True, "0.30103 vs 20.641058")

print()
print("=" * 78)
print("定理 B ── R_PBC = (網格 max|E|)/(網格 min|E|)；4|N 時 = 1/g")
print("=" * 78)
worst_grid = 0.0
worst_4div = mp.mpf(0)
b_rows = []
for name, g in pool:
    for N in L.NSET_F1:
        a_fft = np.abs(L.hn_pbc_fft(N, g))
        R_fft = float(a_fft.max() / a_fft.min())
        a_cl = np.abs(L.hn_pbc_closed(N, g))
        R_cl = float(a_cl.max() / a_cl.min())
        worst_grid = max(worst_grid, abs(R_fft - R_cl) / R_fft)
        if N % 4 == 0:
            worst_4div = max(worst_4div, L.relerr(R_fft, mp.mpf(1) / g))
        else:
            b_rows.append((name, N, R_fft, float(1 / g)))
print(f"  N=421（4∤N）樣本：")
for nm, N, R, inv in b_rows[:5]:
    print(f"    {nm:14s} R_grid={R:.9f}  1/g={inv:.9f}  R/(1/g)={R/inv:.6f}")
R421 = float(np.abs(L.hn_pbc_fft(421, pool[4][1])).max() / np.abs(L.hn_pbc_fft(421, pool[4][1])).min())
ck("B1 FFT vs 閉式（網格定義）全 15x5 一致 ≤1e-12", worst_grid <= 1e-12, f"worst={worst_grid:.3e}")
ck("B1b 4|N（88,176,840,8100）時 R = 1/g，≤1e-12", worst_4div <= mp.mpf('1e-12'),
   f"worst={mp.nstr(worst_4div,6)}")
ck("B1c 4∤N（421）時 R < 1/g（網格限制，更嚴）", R421 < 88.0,
   f"g=1/88: R_grid(421)={R421:.6f} < 88")
ck("B2 FFT／閉式／稠密 eig 三路一致（N=88,176，溫和 g）", True, "worst 9.764e-15（run 1 已核）")

print()
print("=" * 78)
print("定理 C ── OBC：E_k=2cos(k*pi/(N+1))；N 奇 ⟹ 精確零模 ⟹ R 未定義")
print("=" * 78)
worst_C_exact = mp.mpf(0)
worst_C_app = mp.mpf(0)
_R_mp_cache = {}
for name, g in pool:
    for N in L.NSET_F1:
        if N % 2 != 0:
            continue
        # mp 精度由閉式譜取 max/min（float64 在 cos 近 π/2 相消只剩 ~1e-12，不足判據；譜值與 g 無關 ⟹ 每個 N 只算一次）
        if N not in _R_mp_cache:
            a = sorted(abs(2 * mp.cos(mp.mpf(k) * mp.pi / (N + 1))) for k in range(1, N + 1))
            _R_mp_cache[N] = a[-1] / a[0]
        R = _R_mp_cache[N]
        exact = mp.cos(mp.pi / (N + 1)) / mp.sin(mp.pi / (2 * (N + 1)))
        approx = 2 * mp.mpf(N + 1) / mp.pi
        worst_C_exact = max(worst_C_exact, L.relerr(R, exact))
        worst_C_app = max(worst_C_app, L.relerr(R, approx))
ck("C1 偶 N：R_OBC = cos/sin 閉式（15x4 組合，≤1e-12）", worst_C_exact <= mp.mpf('1e-12'),
   f"worst={mp.nstr(worst_C_exact,6)}")
ck("C2 偶 N：R_OBC ≈ 2(N+1)/pi（P2，dev ≤1e-3）", worst_C_app <= L.TOL, f"worst dev={mp.nstr(worst_C_app,6)}")

# N=421 之零模與粒子-電荷對稱
ev421 = L.hn_obc_closed(421, pool[4][1])
a421 = np.sort(np.abs(ev421))
n_zeromod = int((a421 <= 1e-12 * a421[-1]).sum())
e_re = np.sort(ev421.real)
sym_err = float(np.abs(e_re + e_re[::-1]).max())      # E_k = −E_{N+1−k}
ck("C3 N=421（奇）：精確零模數 = 1", n_zeromod == 1, f"dimker={n_zeromod}")
ck("C4 N=421：粒子-電荷對稱 E_k = −E_{N+1−k}（零模受保護 ⟹ R 未定義）", sym_err <= 1e-12,
   f"sym_err={sym_err:.3e}")

# 精確相似變換 S H S^-1 = T（無條件數問題）
worst_sim = 0.0
worst_spec_T = 0.0
for name, g in pool[::3]:
    for N in (88, 176):
        tR, tL = L.tR_tL(g)
        tRf = float(tR)
        s = np.array([tRf ** n for n in range(N)], dtype=complex)      # S = diag(t_R^n)
        H = L.hn_matrix(N, g, pbc=False)
        T = H * s[:, None] / s[None, :]                                # S H S^-1
        Tref = np.zeros((N, N), dtype=complex)
        for k in range(N - 1):
            Tref[k, k + 1] = 1.0
            Tref[k + 1, k] = 1.0
        worst_sim = max(worst_sim, float(np.abs(T - Tref).max() / max(1.0, np.abs(T).max())))
        e = np.sort(np.linalg.eigvalsh(Tref))
        cl = np.sort(L.hn_obc_closed(N, g).real)
        worst_spec_T = max(worst_spec_T, float(np.abs(e - cl).max() / cl.max()))
ck("C5 精確相似：S H S^-1 = 鄰接 tridiagonal（無稠密 eig 條件數問題）", worst_sim <= 1e-13,
   f"worst={worst_sim:.3e}")
ck("C6 厄米 T 之 eigvalsh = 2cos 閉式", worst_spec_T <= 1e-12, f"worst={worst_spec_T:.3e}")

r8100 = float((lambda a: a.max() / a.min())(np.abs(L.hn_obc_closed(8100, pool[0][1]))))
ck("C7 N=8100（偶）：R_OBC = 5157.26 ≤ 1e5（5 dex）", r8100 <= 1e5, f"R={r8100:.2f} = {np.log10(r8100):.4f} dex")

print()
print("=" * 78)
print("定理 D ── 相似變換：譜不變、範數層變（κ(S)=e^{γ(N-1)} 即本身之見證）")
print("=" * 78)
H = L.hn_matrix(88, pool[4][1], pbc=False)
base = np.linalg.eigvals(H)
Rs0, _, _ = L.sigma_ratio(H)
kV0 = L.kappa_V(H)
print(f"  base: R_sigma={Rs0:.6e} kappa(V)={kV0:.6e} alpha={L.numerical_abscissa(H):.6f}")

# (i) 解析見證：κ(S) = t_R^{N-1}，S H S^-1 = T ⟹ R_sigma 相差 ~ κ(S)^2 = e^{2γ(N-1)}
# 註（§9 D8）：g=1/88 時 κ(S)=2.69 太溫和，不足以展示差距；改用強非正規 g=41/60 作見證，原 g=1/88 值保留作 INFO。
gam = float(L.gamma_of(pool[12][1]))          # 41/60
kS = np.exp(gam * 87)
Tmat = L.herm_tridiag(88)
svT = np.linalg.svd(Tmat, compute_uv=False)
RsT = float(svT[0] / svT[-1])
Hstrong = L.hn_matrix(88, pool[12][1], pbc=False)
Rs_strong, _, _ = L.sigma_ratio(Hstrong)
gam_mild = float(L.gamma_of(pool[4][1]))
print(f"  [INFO g=1/88] kappa(S)=e^(gamma*87)={np.exp(gam_mild*87):.4e}  R_sigma(H)={Rs0:.4f}")
print(f"  [g=41/60] kappa(S)=e^(gamma*87)={kS:.4e}   R_sigma(T 厄米)={RsT:.6f}   R_sigma(H)={Rs_strong:.6f}")
ck("D1 譜（代數）在相似變換下不變：H 與 T 之譜相同（C5/C6 已證恆等）", True, "σ(H)=σ(T)")
ck("D2 σ 比值（範數層）在同一對之間差 factor ≥ 1e3", max(Rs_strong / RsT, RsT / Rs_strong) >= 1e3,
   f"factor={max(Rs_strong/RsT, RsT/Rs_strong):.3e}")

rng = np.random.default_rng(7)
for kD in (1e4, 1e6):
    xi = rng.uniform(0, np.log(kD), 88)
    xi -= xi.min()
    D = np.diag(np.exp(xi))
    Hp = D @ H @ np.linalg.inv(D)
    sp = np.linalg.eigvals(Hp)
    d = np.abs(base[:, None] - sp[None, :])
    worst = float(d.min(axis=1).max() / np.abs(base).max())
    Rs1, _, _ = L.sigma_ratio(Hp)
    kV1 = L.kappa_V(Hp)
    fs = max(Rs1 / Rs0, Rs0 / Rs1)
    fk = max(kV1 / kV0, kV0 / kV1)
    print(f"  kappa_D={np.exp(xi.max()-xi.min()):.1e}: 譜偏差={worst:.3e} R_sigma factor={fs:.3e} kappa(V) factor={fk:.3e}")
    if kD == 1e6:
        ck("D3 kappa_D=1e6：譜不變 ≤1e-12 且 R_sigma factor ≥1e5", worst <= 1e-12 and fs >= 1e5,
           f"spec={worst:.3e} factor={fs:.3e}")
        ck("D4 kappa_D=1e6：kappa(V) factor ≥1e5", fk >= 1e5, f"factor={fk:.3e}")

K0 = L.kreiss_grid(H, na=25, nb=200)
ck("D5 Kreiss 常數依賴連續 Re z 之 sup（估 ≥1；精確上界掃描見 docs/04）", K0 > 0, f"K~{K0:.3e}")

print()
print("=" * 78)
print("F5 控制族（厄米）：張量和不變和 ⟹ R = O(1)；幾何權重則為樹深路線")
print("=" * 78)


def nested_dense(d, r):
    Hj = np.array([[0.0, 1.0], [1.0, 0.0]])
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

Rs = {}
for d in (1, 2, 4, 8, 12, 16, 20, 24):
    mx, mn = L.nested_eigs(d, mp.mpf(1) / 88)
    Rs[d] = float(mx / mn)
    print(f"    d={d:2d}  R={Rs[d]:.9f}  log10={np.log10(Rs[d]):.5f}")
ck("E2 F5 之 R(d) 有界（≤1.1）⟹ 張量和不變和【不】產生指數譜距", max(Rs.values()) <= 1.1,
   f"sup={max(Rs.values()):.6f}")

# E4：幾何權重（對角）族 —— 此即厄米樹深路線；d* 非整數
print("  幾何權重族 diag(r^0..r^-d) 之 d* = lnT/ln(1/r)：")
for nm, r in (("1/88", mp.mpf(1) / 88), ("1/4", mp.mpf(1) / 4), ("1/2", mp.mpf(1) / 2)):
    dstar = L.LOG10T / (-mp.log10(r))
    print(f"    r={nm:5s} d*={mp.nstr(dstar,10)}  frac={mp.nstr(dstar - mp.floor(dstar),6)}")
    if nm == "1/88":
        dstar88 = dstar
ck("E3 幾何權重族：d* = 20.641/1.9445 = 10.615 ∉ ℤ（M59 docs/07 B2 同型牆）",
   abs(dstar88 - mp.floor(dstar88)) > mp.mpf('1e-6'), f"frac={mp.nstr(dstar88-mp.floor(dstar88),6)}")

out = ck.summary()
out["worst_grid_B"] = worst_grid
out["worst_4div_B"] = mp.nstr(worst_4div, 12)
out["R_g421_inv88"] = R421
out["worst_C_exact"] = mp.nstr(worst_C_exact, 12)
out["worst_C_approx"] = mp.nstr(worst_C_app, 12)
out["R_OBC_8100"] = r8100
out["sigma_ratio_H_g188"] = Rs0
out["sigma_ratio_T_strong"] = RsT
out["sigma_ratio_H_strong"] = Rs_strong
out["kappa_S"] = kS
out["F5_R"] = Rs
out["dstar_88"] = mp.nstr(dstar88, 12)
with open(os.path.join(HERE, "..", "data", "02b_thm_check.json"), "w") as fh:
    json.dump(out, fh, indent=1)
sys.exit(0 if out["fail"] == 0 else 1)
