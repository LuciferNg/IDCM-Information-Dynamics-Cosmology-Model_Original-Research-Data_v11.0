#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M6 scripts/37_m1_m8_consistency.py — 收 M1 六項結構陳述 ＋ 接入 M8 池密度通則
================================================================================
來源
  M1（12-21 14:49）六項結構陳述（皆其機核）：鏡像／對偶形／零殘差 no-go／F0-F1／Galois 分層／多檔槽位
  M8（12-21 17:34）池密度通則：λ ≈ N_in·2·tol/(10^Δ − 1)，安全係數 ≥10 ⟹ λ_pred ≤ 1e−3 方稱真負
  M63（12-21 02:40）T_ring 正典仲裁：2π/ω_ring = 84.634932 Gyr（84.637 為 stale）
  M1（12-21 04:12）M₀ 安全窗 [−0.40093522 %, +0.15913826 %]

判據（事前寫死，見各 V 之 assert 表達式）
  V1 鏡像恆等式 γ_n + γ_{44−n} = 4（n=1..43）      max|·−4| ≤ 1e−40
  V2 對偶形 λ_max(k) = 4 + Σ_{j=1}^{k−1} γ_{44−j}  max|·| ≤ 1e−40（k=1..44）；λ_max(44) = 90 ± 1e−40
  V3 Galois 分層（n=1..44）sizes == [20,10,5,5,2,1,1]；traces == {40,20,9,11,4,2,4}；Σ = 90 ± 1e−40
  V4 秩：Gram(u_1..u_44) 秩 == 20（核 24，到 K）；mod ℚ 秩 == 19（核 25，M1 之數）⟹ 兩者一致
  V5 M8 λ：三族 max_δ [N(δ)·tol/δ] ≤ 1e−3（含 ≥10× 安全係數）
  V6 T_ring 正典 2π/ω_ring vs 84.634932（M63）≤ 1e−6 Gyr；vs 84.637 之差 ≫
  V7 M₀ 位置 |27.900915 − 27.9009145112| / 27.9009145112 = 1.75e−8 ⟹ 深在安全窗內
輸出：data/37_m1_m8_consistency.json
"""
import json
import itertools
from fractions import Fraction
from math import gcd

import mpmath as mp

mp.mp.dps = 55
N, N_D = 88, 44
M0 = mp.mpf("27.900915")
X = mp.mpf("2.56")
TARGET = X / M0
TOL = mp.mpf("1e-10")

GAM = [None] + [4 * mp.sin(mp.pi * mp.mpf(n) / N) ** 2 for n in range(1, N_D + 1)]
U = [None] + [2 * mp.cos(mp.pi * mp.mpf(n) / N) for n in range(1, N_D + 1)]  # u_n = 2cos(πn/44)
G38 = [0.0] + [float(g) for g in GAM[1:]]
G0 = [mp.mpf(0)] + GAM[1:]          # γ_0 = 0（半環 45 模完整譜）

print("=" * 96)
print(f"M6 scripts/37 — M1 六項陳述 ＋ M8 λ 通則接入｜X/M₀ = {mp.nstr(TARGET, 16)}")
print("=" * 96)

checks = {}

# ── V1 鏡像恆等式 ─────────────────────────────────────────────────────
d1 = max(abs(GAM[n] + GAM[44 - n] - 4) for n in range(1, 44))
checks["V1_mirror_identity"] = d1 <= mp.mpf("1e-40")
print(f"  V1 鏡像 γ_n+γ_(44−n) = 4（n=1..43）：max|·−4| = {mp.nstr(d1, 4)} ⟹ {checks['V1_mirror_identity']}")

# ── V2 對偶形 ────────────────────────────────────────────────────────
# 半環 45 模（n=0..44）之 k 個最大 γ 之和
def lam_max(k):
    return sum(sorted(G0, reverse=True)[:k])


d2 = max(abs(lam_max(k) - (4 + sum(GAM[44 - j] for j in range(1, k)))) for k in range(1, 45))
d2b = abs(lam_max(44) - 90)
checks["V2_dual_form"] = d2 <= mp.mpf("1e-40") and d2b <= mp.mpf("1e-40")
print(f"  V2 對偶形 λ_max(k) = 4 + Σγ_(44−j)（k=1..44）：max|·| = {mp.nstr(d2, 4)}")
print(f"     λ_max(44) = {mp.nstr(lam_max(44), 20)} ⟹ |·−90| = {mp.nstr(d2b, 4)}")

# ── V3 Galois 分層（n=1..44，群 (ℤ/88)^* mod ±）────────────────────────
UNITS = [a for a in range(1, 88) if gcd(a, 88) == 1]


def orbit_rep(n):
    """n ∈ 1..44 ⟹ 軌道代表（最小元）"""
    orbits, seen = [], set()
    if n in seen:
        return None
    cur, stack = set(), [n]
    while stack:
        x = stack.pop()
        if x in cur:
            continue
        cur.add(x)
        for a in UNITS:
            r = (a * x) % 88
            y = min(r, 88 - r) if r else 0
            if 1 <= y <= 44 and y not in cur:
                stack.append(y)
    return frozenset(cur)


seen, orbits = set(), []
for n in range(1, 45):
    if n in seen:
        continue
    o = orbit_rep(n)
    orbits.append(o)
    seen |= set(o)
sizes = sorted((len(o) for o in orbits), reverse=True)
traces = sorted((sum(GAM[m] for m in o) for o in orbits), reverse=True)
traces_int = [int(round(float(t))) for t in traces]
sum_traces = sum(traces)
d3 = max(abs(t - round(float(t))) for t in traces)
checks["V3_galois_strata"] = (sizes == [20, 10, 5, 5, 2, 1, 1]
                              and traces_int == sorted([40, 20, 9, 11, 4, 2, 4], reverse=True)
                              and abs(sum_traces - 90) <= mp.mpf("1e-40"))
print(f"  V3 Galois（n=1..44）：軌道 {len(orbits)}｜sizes {sizes}")
print(f"     traces {traces_int}｜Σ = {mp.nstr(sum_traces, 12)}｜整數性 max|t−round| = {mp.nstr(d3, 3)}")

# ── V4 秩（精確 Gram，Integer + Fraction 消元）─────────────────────────
# Tr_L(ζ^j)（L = ℚ(ζ_88)）= c_88(j) = μ(88/g)·φ(88)/φ(88/g)，g = gcd(j mod 88, 88)
_PHI = {1: 1, 2: 1, 4: 2, 8: 4, 11: 10, 22: 10, 44: 20, 88: 40}
_MU = {1: 1, 2: -1, 4: 0, 8: 0, 11: -1, 22: 1, 44: 0, 88: 0}


def T(j):
    """Tr_L(ζ^j)，L = ℚ(ζ_88)"""
    r = j % 88
    g = gcd(r, 88) if r else 88
    m = 88 // g
    return Fraction(_MU[m] * 40, _PHI[m])


def gram(rows):
    # Tr_K = (1/2)Tr_L；u_m u_n = ζ^(m+n)+ζ^(m−n)+ζ^(n−m)+ζ^(−m−n)
    return [[Fraction(1, 2) * (T(m + n) + T(m - n) + T(n - m) + T(-(m + n))) for n in rows]
            for m in rows]


def rank_frac(Mt):
    Mt = [row[:] for row in Mt]
    r, nr, nc = 0, len(Mt), len(Mt[0])
    for c in range(nc):
        p = next((i for i in range(r, nr) if Mt[i][c] != 0), None)
        if p is None:
            continue
        Mt[r], Mt[p] = Mt[p], Mt[r]
        pv = Mt[r][c]
        Mt[r] = [x / pv for x in Mt[r]]
        for i in range(nr):
            if i != r and Mt[i][c] != 0:
                f = Mt[i][c]
                Mt[i] = [a - f * b for a, b in zip(Mt[i], Mt[r])]
        r += 1
        if r == nr:
            break
    return r


r44 = rank_frac(gram(list(range(1, 45))))
r43 = rank_frac(gram(list(range(1, 44))))
checks["V4_rank"] = (r44 == 20 and r43 == 20)
print(f"  V4 Gram 秩：u_1..u_44 ⟹ {r44}（核 44−{r44} = {44 - r44}）｜u_1..u_43 ⟹ {r43}")
print(f"     ⟹ 到 K 秩 {r44}／核 {44 - r44}（我方）｜mod ℚ 秩 {r44 - 1}／核 {44 - (r44 - 1)}（M1 之 19/25）")

# ── V5 M8 λ 通則接入三族（docs/31 之 A/B/C）───────────────────────────
bands = [mp.mpf("1e-3"), mp.mpf("1e-4"), mp.mpf("1e-5"), mp.mpf("1e-6")]


def count_bands(vals):
    return {str(b): sum(1 for v in vals if abs(v - TARGET) <= b) for b in bands}


# A 族：Σσ_nγ_n（σ∈{0,1}），列舉 sum ≤ target + 1e−3（供密度用）
valsA, cntA = [], 0
lim = TARGET + bands[0]
idx = sorted(range(1, N_D + 1), key=lambda i: G38[i])


def dfs(pos, s, chosen):
    global cntA
    if s > lim:
        return
    cntA += 1
    valsA.append(s)
    for k in range(pos, len(idx)):
        i = idx[k]
        if s + G38[i] > lim:
            break
        dfs(k + 1, s + G38[i], chosen + [i])


dfs(0, mp.mpf(0), [])
# B 族：譜比 ＋ 除純量
valsB = []
for a in range(1, N_D + 1):
    for b in range(1, N_D + 1):
        if a != b:
            valsB.append(GAM[a] / GAM[b])
for a in range(1, N_D + 1):
    for k in (2, 3, 4, 44, 88, 90):
        valsB.append(GAM[a] / k)
# C 族：稀疏整數（支撐 ≤2 且 |c| ≤ 2；支撐 3 且 |c| = 1）
valsC = []
singles = [((n, c), c * GAM[n]) for n in range(1, N_D + 1) for c in (1, -1, 2, -2)]
valsC += [v for _, v in singles]
for i in range(len(singles)):
    for j in range(i + 1, len(singles)):
        (n1, c1), v1 = singles[i]
        (n2, c2), v2 = singles[j]
        if n1 >= n2:
            continue
        valsC.append(v1 + v2)
for sub in itertools.combinations(range(1, N_D + 1), 3):
    for sg in itertools.product((1, -1), repeat=3):
        valsC.append(sum(sg[k] * GAM[sub[k]] for k in range(3)))

fam = {"A": (valsA, cntA), "B": (valsB, len(valsB)), "C": (valsC, len(valsC))}
lam_tab, worst = {}, mp.mpf(0)
for name, (vals, cnt) in fam.items():
    nb = count_bands(vals)
    lam = {b: mp.mpf(n) * TOL / mp.mpf(b) for b, n in nb.items()}
    lm = max(lam.values())
    worst = max(worst, lm)
    lam_tab[name] = {"candidates": cnt, "bands": nb,
                     "lambda": {b: float(v) for b, v in lam.items()}, "max_lambda": float(lm)}
    print(f"  V5 {name} 族：候選 {cnt}｜N(δ) {nb}")
    print(f"     λ(δ)=N·tol/δ：{ {b: mp.nstr(v, 3) for b, v in lam.items()} }｜max = {mp.nstr(lm, 4)}")
checks["V5_lambda_powered"] = worst <= mp.mpf("1e-3")
print(f"  V5 三族 max λ = {mp.nstr(worst, 4)} ⟹ ≤ 1e−3（含 ≥10× 安全係數）⟹ {checks['V5_lambda_powered']}")

# ── V6 T_ring 正典（M63 仲裁）────────────────────────────────────────
C_LIGHT, R_WORLD, MPC, GYR = (mp.mpf("299792458"), mp.mpf("1.2743668e26"),
                             mp.mpf("3.0856775814913673e22"), mp.mpf("3.15576e16"))
W_RING_S = C_LIGHT / R_WORLD                       # rad/s
T_RING = 2 * mp.pi / W_RING_S / GYR                # Gyr
t_m63, t_stale = mp.mpf("84.634932"), mp.mpf("84.637")
checks["V6_tring_canonical"] = abs(T_RING - t_m63) <= mp.mpf("1e-6")
print(f"  V6 T_ring = 2π/ω_ring = {mp.nstr(T_RING, 12)} Gyr｜M63 84.634932 差 {mp.nstr(T_RING - t_m63, 3)}")
print(f"     vs stale 84.637 差 {mp.nstr(T_RING - t_stale, 3)}（rel {mp.nstr(abs(T_RING / t_stale - 1), 3)}）")

# ── V7 M₀ 安全窗位置 ────────────────────────────────────────────────
m_ref = mp.mpf("27.9009145112")
rel = M0 / m_ref - 1
checks["V7_m0_in_window"] = (mp.mpf("-0.0040093522") < rel < mp.mpf("0.0015913826"))
print(f"  V7 M₀ = {M0} vs M1 參考 {m_ref}：rel = {mp.nstr(rel, 4)} ⟹ 窗 [−0.40093522 %, +0.15913826 %] 內 = {checks['V7_m0_in_window']}")

npass = sum(1 for v in checks.values() if v)
print("-" * 96)
print(f"  合計 {npass}/{len(checks)} PASS")
json.dump({"checks": checks, "pass": npass, "fail": len(checks) - npass, "total": len(checks),
           "V1_max_dev": float(d1), "V2_max_dev": float(d2), "V2_lam_max_44": float(lam_max(44)),
           "V3_sizes": sizes, "V3_traces": traces_int, "V3_sum": float(sum_traces),
           "V4_rank44": r44, "V4_rank43": r43, "V4_kernel_toK": 44 - r44, "V4_kernel_modQ": 44 - (r44 - 1),
           "V5": lam_tab, "V5_worst_lambda": float(worst),
           "V6_T_ring_Gyr": float(T_RING), "V7_rel": float(rel)},
          open("data/37_m1_m8_consistency.json", "w"), ensure_ascii=False, indent=1)
print("  data/37_m1_m8_consistency.json 已寫")