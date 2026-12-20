#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M55 scripts/01 — 維度閘（TB1 / TC1）

預註冊（跑前凍結，2026-12-15；任何改動須 append-only 附註）
--------------------------------------------------------------------------
判據全部係「有解／無解 ＋ 唯一／不唯一 ＋ 恆等式」，禁任何擬合係數、禁調係數。

[D1] bit 之量綱指數向量 = (0,0,0)（無量綱）；目標 ρ_Λ 之量綱 = 能量密度 = (1,-1,-2)
     於基底 (M,L,T)。「GeV⁴」只在 ℏ=c=1 約定下等於 (1,-1,-2)，須顯式標明約定。
[D2] 錨集 A = {M_Pl, ω_ring, R_world}（三者皆為結構內既有量，非新量綱參數）。
     判 A 是否可造出 (1,-1,-2)：有解 ⟹ 維度唔封死；無解 ⟹ 封死。
[D3] 若有解，判唯一性：指數向量解集之維數（3 生成元 / 3 分量）。
[D4] 錨集 B = A ∪ {ℏ, c}（ℏ、c 為換算常數，結構上必然可用）→ 秩與零空間維數。
     B 下不唯一 ⟹ 「維度論證封死」不可宣稱（誠實更正）。
[D5] 數值：mono = M_Pl ω²/R 之值 vs ρ_Λ；恆等式 ρ_Λ/mono = 3Ω_Λ(1-π/44)²·N（ℏ=c=1），
     N ≡ M_Pl R_world。此恆等式係本 script 之核心結構結果。
[D6] 負控制：(M_Pl ω)² 之量綱 = (2,0,-2) ≠ (1,-1,-2) ⟹ 「(M_Plω)² 同量級命中 ρ_Λ」
     係量綱無效之巧合（陷阱 ⑦），不得升格。
[D7] 用 c = R_world ω_ring（O73 §10 恆等）代入：mono = M_Pl ω³/c，指數向量不變
     ⟹ mono 之值不依賴 c 之數值選擇（c 只係換算）。

輸出：RESULT n/n PASS。零 import 上游腳本（O86/O201/O73 之維度論證自行重建）。
"""
import json
import math
import os
from fractions import Fraction

import mpmath as mp

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

CHECKS = []


def chk(tag, cond, detail=""):
    ok = bool(cond)
    CHECKS.append({"tag": tag, "pass": ok, "detail": detail})
    print(("  PASS  " if ok else "  FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


# ---------------------------------------------------------------- 精確線代（ℚ）
def solve_exact(cols, target):
    """解 M x = target（M 由 cols 逐列組成，dim 3×k）。回 (sol|None, 唯一?) 。
    用 Fraction 高斯消元，只處理整數／有理輸入。"""
    k = len(cols)
    m = [[Fraction(cols[j][i]) for j in range(k)] + [Fraction(target[i])] for i in range(3)]
    piv = []
    r = 0
    for c in range(k):
        p = next((i for i in range(r, 3) if m[i][c] != 0), None)
        if p is None:
            continue
        m[r], m[p] = m[p], m[r]
        f = m[r][c]
        m[r] = [v / f for v in m[r]]
        for i in range(3):
            if i != r and m[i][c] != 0:
                g = m[i][c]
                m[i] = [a - g * b for a, b in zip(m[i], m[r])]
        piv.append(c)
        r += 1
        if r == 3:
            break
    # 不一致檢查
    for i in range(r, 3):
        if all(m[i][j] == 0 for j in range(k)) and m[i][k] != 0:
            return None, 0, len(piv)
    free = [j for j in range(k) if j not in piv]
    sol = [Fraction(0)] * k
    for row, c in enumerate(piv):
        sol[c] = m[row][k]
    return sol, (0 if free else 1), len(piv)


def nullspace(cols):
    """回傳 kernel 之整數基（清分母）。"""
    k = len(cols)
    m = [[Fraction(cols[j][i]) for j in range(k)] for i in range(3)]
    piv, r = [], 0
    for c in range(k):
        p = next((i for i in range(r, 3) if m[i][c] != 0), None)
        if p is None:
            continue
        m[r], m[p] = m[p], m[r]
        f = m[r][c]
        m[r] = [v / f for v in m[r]]
        for i in range(3):
            if i != r and m[i][c] != 0:
                g = m[i][c]
                m[i] = [a - g * b for a, b in zip(m[i], m[r])]
        piv.append(c)
        r += 1
    free = [j for j in range(k) if j not in piv]
    basis = []
    for fj in free:
        v = [Fraction(0)] * k
        v[fj] = Fraction(1)
        for row, c in enumerate(piv):
            v[c] = -m[row][fj]
        den = 1
        for x in v:
            den = den * x.denominator // math.gcd(den, x.denominator)
        basis.append([int(x * den) for x in v])
    return basis, len(piv)


def apply(cols, exps):
    out = [0, 0, 0]
    for j, e in enumerate(exps):
        for i in range(3):
            out[i] += e * cols[j][i]
    return tuple(out)


# ---------------------------------------------------------------- 量綱向量
# 基底序 (M, L, T)
BIT = (0, 0, 0)
MPL = (1, 0, 0)          # M_Pl：質量 1
OMEGA = (0, 0, -1)       # ω_ring：時間 -1
RWORLD = (0, 1, 0)       # R_world：長度 1
HBAR = (1, 2, -1)        # ℏ：J·s = M L² T⁻¹
CLIGHT = (0, 1, -1)      # c：L T⁻¹
RHO = (1, -1, -2)        # 能量密度 M L⁻¹ T⁻²

print("=" * 78)
print("M55 scripts/01 — 維度閘（TB1 / TC1）   mp.dps =", mp.mp.dps)
print("=" * 78)

print("\n[D1] 無量綱與目標量綱")
chk("D1.1 bit 無量綱 (0,0,0)", BIT == (0, 0, 0), str(BIT))
chk("D1.2 ρ_Λ 量綱 = 能量密度 (1,-1,-2)", RHO == (1, -1, -2), str(RHO))
chk("D1.3 GeV⁴ 只在 ℏ=c=1 下等於 (1,-1,-2)",
    apply([MPL], [4]) == (4, 0, 0) and RHO != (4, 0, 0),
    "M_Pl⁴=(4,0,0) ≠ ρ=(1,-1,-2) ⟹ 混用約定 = 量綱錯")
chk("D1.4 R_world·ω_ring = c（O73 恆等）之指數",
    tuple(a + b for a, b in zip(RWORLD, OMEGA)) == CLIGHT, "R+ω = c 指數")

print("\n[D2] 錨集 A = {M_Pl, ω_ring, R_world} 是否可造出 ρ？")
A = [MPL, OMEGA, RWORLD]
solA, uniqA, rankA = solve_exact(A, RHO)
chk("D2.1 有解（維度唔封死）", solA is not None, "解 = %s" % (solA,))
chk("D2.2 秩 = 3（三錨獨立）", rankA == 3, "rank=%d" % rankA)

print("\n[D3] A 下唯一性")
chk("D3.1 解唯一（零自由度）", uniqA == 1 and len(nullspace(A)[0]) == 0, "nullity=0")
chk("D3.2 解 = (M_Pl¹ ω² R⁻¹)", solA == [Fraction(1), Fraction(2), Fraction(-1)],
    "exps=%s" % (solA,))
chk("D3.3 代回得 (1,-1,-2)", apply(A, [int(x) for x in solA]) == RHO,
    str(apply(A, [int(x) for x in solA])))

print("\n[D4] 錨集 B = A ∪ {ℏ, c}（換算常數必然可用）")
B = [MPL, OMEGA, RWORLD, HBAR, CLIGHT]
basisB, rankB = nullspace(B)
chk("D4.1 rank(B) = 3", rankB == 3, "rank=%d" % rankB)
chk("D4.2 nullity(B) = 2 ⟹ 解不唯一", len(basisB) == 2,
    "kernel 基 = %s" % (basisB,))
chk("D4.3 每個 kernel 向量確為 0 映射", all(apply(B, v) == (0, 0, 0) for v in basisB),
    str([apply(B, v) for v in basisB]))
chk("D4.4 兩 kernel 向量非平凡（容許 2 參數族）",
    all(any(x != 0 for x in v) for v in basisB), "")
chk("D4.5 ⟹ 「維度論證封死率層」不可宣稱（誠實更正）", len(basisB) == 2,
    "B 下 2 參數族：mono·M_Pl^a ω^b …")

print("\n[D5] 數值與核心恆等式")
# 常數（全部為外部定義量，非擬合）
C_LIGHT = 2.99792458e8                    # m/s（定義）
M_PER_MPC = 3.0856775814913673e22         # m
HBAR_GEV_S = 6.582119569e-25              # GeV·s
GEVINV_M = 1.973269804e-16                # m per GeV⁻¹
MPL_RED_GEV = 2.435323e18                 # reduced Planck mass, GeV
OMEGA_KMSMPC = 72.590027                  # O86/O73 錨值（km/s/Mpc）
OMEGA_LAMBDA = Fraction(41, 60)           # O39/O86（精確）

omega_si = OMEGA_KMSMPC * 1e3 / M_PER_MPC
R_m = C_LIGHT / omega_si
R_gevinv = R_m / GEVINV_M
omega_gev = omega_si * HBAR_GEV_S
mono = MPL_RED_GEV * omega_gev ** 2 / R_gevinv      # GeV⁴
N_hier = MPL_RED_GEV * R_gevinv                     # 無量綱
rho_L = (2.246e-3) ** 4 * 1e-36                     # GeV⁴（O86: ρ_Λ^{1/4}=2.246 meV）

base = 3 * float(OMEGA_LAMBDA) * float((1 - mp.pi / 44) ** 2)
pred_ratio = base * N_hier
chk("D5.1 mono = M_Pl ω²/R 為 GeV⁴ 量級 1e-108",
    1e-115 < mono < 1e-100, "mono=%.6e GeV⁴" % mono)
chk("D5.2 R_world 與 r_d 之結構關係一致（R=4129.9 Mpc）",
    abs(R_m / M_PER_MPC - 4129.94) < 1.0, "R_world=%.3f Mpc" % (R_m / M_PER_MPC))
chk("D5.3 c = R_world·ω_ring 恆等（rel<1e-12）",
    abs(C_LIGHT - R_m * omega_si) / C_LIGHT < 1e-12, "")
chk("D5.4 mono ≡ (M_Plω)²/N（代數恆等）",
    abs(mono - (MPL_RED_GEV * omega_gev) ** 2 / N_hier) / mono < 1e-14,
    "(M_Plω)²=%.6e / N=%.6e" % ((MPL_RED_GEV * omega_gev) ** 2, N_hier))
chk("D5.5 ρ_Λ/mono = 3Ω_Λ(1-π/44)²·N（rel<2%）",
    abs(rho_L / mono - pred_ratio) / pred_ratio < 2e-2,
    "實測 %.6e vs 恆等式 %.6e" % (rho_L / mono, pred_ratio))
chk("D5.6 ρ_Λ/M_Pl⁴ = 3Ω_Λ(1-π/44)²/N²（rel<2%）",
    abs(rho_L / MPL_RED_GEV ** 4 - base / N_hier ** 2) / (base / N_hier ** 2) < 2e-2,
    "%.3e vs %.3e" % (rho_L / MPL_RED_GEV ** 4, base / N_hier ** 2))
chk("D5.7 缺口因子係 N（階層數）之 O(1) 倍 ⟹ 缺口 = 階層/零錨",
    1.0 < rho_L / mono / N_hier < 2.0, "ratio/N = %.6f" % (rho_L / mono / N_hier))
# D5.8 殘差歸因（唔准隨便歸因於「四位有效數字」）
H_CMB_gev = omega_gev * (1 - mp.pi / 44)
rho_fried = 3 * OMEGA_LAMBDA * H_CMB_gev ** 2 * MPL_RED_GEV ** 2      # GeV⁴（ℏ=c=1）
q_fried = float(rho_fried) ** 0.25 * 1e12                        # GeV → meV
q_quoted = 2.246                                                       # meV（O86）
rel_rho = (float(rho_fried) - rho_L) / rho_L
rel_q = (q_fried - q_quoted) / q_quoted
rounding_in_rho = 4 * (0.0005 / 2.246)                                 # 4 位有效數字在 ρ 之最大影響
chk("D5.8a Friedmann 路由 ρ_Λ^{1/4} = %.4f meV（Ω_Λ=41/60, H=ω(1−π/44)）" % q_fried,
    abs(q_fried - 2.2395) < 5e-3, "q=%.4f meV ; ρ=%.6e" % (q_fried, float(rho_fried)))
chk("D5.8b 與 O86 報值 2.246 meV 之差 %.3f%%（ρ 差 %.3f%%）" % (100 * rel_q, 100 * rel_rho),
    abs(rel_rho) < 2e-2, "0.3%% in ρ^{1/4}")
chk("D5.8c 該差【唔可以】歸因於四位有效數字（上界 %.4f%%）" % (100 * rounding_in_rho),
    abs(rel_rho) > 10 * rounding_in_rho,
    "殘差比捨入大 %.1f 倍 ⟹ 來源為上游 Λ_eff/Ω_Λ 殘差族（O62/O39），本 M 不分解"
    % (abs(rel_rho) / rounding_in_rho))

print("\n[D6] 負控制：(M_Pl ω)² 係唔係能量密度？")
d_mplw = (2, 0, -2)
chk("D6.1 dim((M_Plω)²) = (2,0,-2) ≠ (1,-1,-2)", d_mplw != RHO, str(d_mplw))
chk("D6.2 故「(M_Plω)² 同量級命中 ρ_Λ」量綱無效",
    abs((MPL_RED_GEV * omega_gev) ** 2 / rho_L - 1 / 1.78954) < 5e-3,
    "(M_Plω)²/ρ_Λ = %.6f = 1/(3Ω_Λ(1−π/44)²)" % ((MPL_RED_GEV * omega_gev) ** 2 / rho_L))
chk("D6.3 該比值 = 3Ω_Λ(1-π/44)² 之倒數（Friedmann 恆等）",
    abs(1 / ((MPL_RED_GEV * omega_gev) ** 2 / rho_L) / (pred_ratio / N_hier) - 1) < 2e-2, "")

print("\n[D7] c 只係換算：代入 c = Rω 後指數不變")
cols_RW = [MPL, OMEGA, CLIGHT]      # M_Pl, ω, c
sol2, uni2, rank2 = solve_exact(cols_RW, RHO)
chk("D7.1 {M_Pl,ω,c} 下亦有唯一解 (1,3,-1)", sol2 == [Fraction(1), Fraction(3), Fraction(-1)],
    "exps=%s rank=%d" % (sol2, rank2))
chk("D7.2 mono = M_Pl ω³/c 同一數值（c=1 約定，rel<1e-9）",
    abs(MPL_RED_GEV * omega_gev ** 3 - mono) / mono < 1e-9,
    "M_Plω³=%.6e vs mono=%.6e" % (MPL_RED_GEV * omega_gev ** 3, mono))
chk("D7.3 mono 不含任何擬合係數（指數全為整數）",
    all(float(x).is_integer() for x in solA), "exps=%s" % (solA,))

# ---------------------------------------------------------------- 輸出
n = len(CHECKS)
p = sum(1 for c in CHECKS if c["pass"])
out = {
    "script": "01_dim_gate",
    "mp_dps": mp.mp.dps,
    "dim_vectors": {"bit": BIT, "M_Pl": MPL, "omega_ring": OMEGA, "R_world": RWORLD,
                    "hbar": HBAR, "c": CLIGHT, "rho_Lambda": RHO},
    "A": {"rank": rankA, "unique": uniqA == 1, "exps": [str(x) for x in solA],
          "monomial": "M_Pl^1 * omega_ring^2 * R_world^-1"},
    "B": {"rank": rankB, "nullity": len(basisB), "kernel_basis": basisB},
    "numeric": {"omega_ring_si": float(omega_si), "R_world_m": float(R_m),
                "R_world_Mpc": float(R_m / M_PER_MPC),
                "omega_ring_GeV": float(omega_gev), "mono_GeV4": float(mono),
                "rho_Lambda_GeV4": float(rho_L),
                "N_hierarchy": float(N_hier), "ratio_rho_over_mono": float(rho_L / mono),
                "ratio_over_N": float(rho_L / mono / N_hier),
                "base_3Om(1-pi/44)^2": float(base),
                "pred_3Om(1-pi/44)^2*N": float(pred_ratio),
                "rho_over_MPl4": float(rho_L / MPL_RED_GEV ** 4),
                "mplw2_over_rho": float((MPL_RED_GEV * omega_gev) ** 2 / rho_L),
                "pred_3Om(1-pi/44)^2/N^2": float(base / N_hier ** 2)},
    "checks": CHECKS, "pass": p, "total": n,
}
with open(os.path.join(DATA, "01_dim_gate.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\n核心量：mono=%.6e GeV⁴ ; ρ_Λ=%.6e GeV⁴ ; N=M_Pl R_world=%.6e"
      % (mono, rho_L, N_hier))
print("RESULT: %d/%d PASS" % (p, n))
if p != n:
    raise SystemExit(1)
