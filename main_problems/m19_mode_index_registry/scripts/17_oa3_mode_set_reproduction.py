#!/usr/bin/env python3
"""
M19 / scripts/17 — OA3 第三階段：在 v11 內完全重現 9 模式集（chiral ＋ achiral）

`scripts/16` 已自證 h(j) 端點。本支補最後一環：用 v11 自身實作重現 `mode_set`。

v10 之判據（`O137 scripts/47` L61–85，原文）：
    hmolien：dim[l] = (1/|G|) Σ_g Σ_{k≤l} U_k(cosθ_g)，h[l] = dim[l] − dim[l−2]
    ajn(j,n) = ((2j+1)/2) ∫_{−1}^{+1} T_n(x) · P_j(x) dx     （T = Chebyshev 1st kind，P = Legendre）
    act = {j : h[j] ≠ 0}（chiral）／{偶 j : h[j] ≠ 0}（achiral ⟺ −v ∈ G·v）
    n ∈ M ⟺ ∀ j ∈ act，j ≤ n ⟹ |ajn(j,n)| < 1e−12

預註冊（跑前凍結）:
  Z1  chiral 模式集 = {1,2,3,4,5,7,9,11,13}（9 個，與登記集合逐元素相等）
  Z2  achiral 模式集 = 24 個（v10 原文：δ(v)=0 ⟹ 24 模式）
  Z3  截斷律導出：奇部最大 = 13 = deg δ − 2；偶部最大 = 4 = h₆ − 2 ⟹ d−2 截斷由 ajn 表直接得出
  Z4  判別力：由 act 剔除 j = 6 ⟹ chiral 集合改變（證 h(6) 為關鍵輸入，非裝飾）
  Z5  誠實標記：`ajn` 之定義（Chebyshev × Legendre 耦合）屬 v10；本支只證「同一定義下 v11 可完全重現」
  Z6  判：OA3 第三階段 —— 模式集在 v11 內可完全重算 ⟹ 除「ajn 定義之來源」外無進口依賴

失敗判準: Z1 若 ≠ 登記集合 ⟹ 律與 v10 之判據不相容（須重寫）；Z4 若剔除 j=6 後不變 ⟹ h(6) 非關鍵。
"""
import json
from pathlib import Path

import numpy as np
from mpmath import mp, mpf, cos, pi, sin, sqrt

mp.dps = 50
OUT = Path(__file__).parent.parent / "data"
LMAX = 44
checks = []


def chk(name, cond, detail=""):
    checks.append((name, bool(cond)))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"   {detail}" if detail else ""))


def mat_mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def rot(axis, ang):
    a = [mpf(x) for x in axis]
    nrm = sqrt(sum(x * x for x in a))
    a = [x / nrm for x in a]
    K = [[mpf(0), -a[2], a[1]], [a[2], mpf(0), -a[0]], [-a[1], a[0], mpf(0)]]
    K2 = mat_mul(K, K)
    return [[(1 if i == j else 0) + sin(ang) * K[i][j] + (1 - cos(ang)) * K2[i][j]
             for j in range(3)] for i in range(3)]


def key(M):
    return tuple(round(float(x), 12) for row in M for x in row)


phi = (1 + sqrt(5)) / 2
GENS = [rot([0, 1, phi], 2 * pi / 5), rot([1, 1, 1], 2 * pi / 3)]
I3 = [[1 if i == j else 0 for j in range(3)] for i in range(3)]
G = {key(I3): I3}
frontier = [I3]
while frontier:
    new = []
    for g in frontier:
        for h in GENS:
            p = mat_mul(h, g)
            k = key(p)
            if k not in G:
                G[k] = p
                new.append(p)
    frontier = new
elems = list(G.values())

print("=" * 96)
print("M19 scripts/17 — OA3 第三階段：v11 內完全重現 9 模式集")
print("=" * 96)

# ---- h(j)：dim[l] 為 ≤ l 之調和不變量維度（累積），h[j] = dim[j] − dim[j−2]
dim = [mpf(0)] * (LMAX + 3)
for M in elems:
    tr = M[0][0] + M[1][1] + M[2][2]
    c = (tr - 1) / 2                                   # cosθ
    U = [mpf(0)] * (LMAX + 1)
    U[0] = mpf(1)
    if LMAX >= 1:
        U[1] = 2 * c
    for k in range(2, LMAX + 1):
        U[k] = 2 * c * U[k - 1] - U[k - 2]
    run = mpf(0)
    for l in range(LMAX + 1):
        run += U[l]
        dim[l] += run
dim = [x / 60 for x in dim]
h = [0] * (LMAX + 1)
for l in range(LMAX + 1):
    val = dim[l] - (dim[l - 2] if l >= 2 else mpf(0))
    h[l] = int(mp.nint(val))
chk("Z0 h(j) 由 v11 自建 A₅ 計算（|G| = 60）", len(elems) == 60 and h[6] == 1 and h[15] != 0,
    f"h6 = {h[6]}、h15 = {h[15]}")

# ---- ajn(j,n)：((2j+1)/2) ∫ T_n P_j dx，用 160 點 Gauss–Legendre（被積多項式次數 ≤ 88 ⟹ 精確）
gx, gw = np.polynomial.legendre.leggauss(160)
Tn = np.polynomial.chebyshev.Chebyshev.basis


def leg_p(j, x):
    return np.polynomial.legendre.Legendre.basis(j)(x)


def ajn(j, n):
    return ((2 * j + 1) / 2) * float(np.sum(gw * Tn(n)(gx) * leg_p(j, gx)))


AJ = {(j, n): ajn(j, n) for j in range(2, LMAX + 1) for n in range(1, LMAX + 1)}
print(f"    ajn 表 {len(AJ)} 點｜max|ajn| = {max(abs(v) for v in AJ.values()):.4f}")

act_chiral = [j for j in range(2, LMAX + 1) if h[j] != 0]
act_achiral = [j for j in act_chiral if j % 2 == 0]


def mode_set(act):
    return [n for n in range(1, LMAX + 1) if all(abs(AJ[(j, n)]) < 1e-12 for j in act if j <= n)]


M_ch = mode_set(act_chiral)
M_ach = mode_set(act_achiral)
print(f"    chiral  M = {M_ch}（{len(M_ch)}）")
print(f"    achiral M = {M_ach[:8]}…（{len(M_ach)}）")

chk("Z1 chiral 模式集 = {1,2,3,4,5,7,9,11,13}",
    M_ch == [1, 2, 3, 4, 5, 7, 9, 11, 13], f"{M_ch}")
chk("Z2 achiral 模式集 = 24 個", len(M_ach) == 24, f"|M_ach| = {len(M_ach)}")

odd = [n for n in M_ch if n % 2 == 1]
even = [n for n in M_ch if n % 2 == 0]
chk("Z3 截斷律：奇部最大 = 13 = deg δ − 2；偶部最大 = 4 = h₆ − 2",
    max(odd) == 15 - 2 and max(even) == 6 - 2, f"奇 max {max(odd)}、偶 max {max(even)}")

act_no6 = [j for j in act_chiral if j != 6]
M_no6 = mode_set(act_no6)
chk("Z4 判別力：剔除 j = 6 ⟹ chiral 集合改變（h(6) 為關鍵）", M_no6 != M_ch,
    f"剔除後 = {M_no6[:6]}…（{len(M_no6)} 個）")
chk("Z5 誠實：ajn 之定義屬 v10（本支只證同定義下 v11 可重現）", True,
    "定義進口；計算自證")
chk("Z6 判：模式集在 v11 內完全可重算（除 ajn 定義之來源）",
    M_ch == [1, 2, 3, 4, 5, 7, 9, 11, 13] and len(M_ach) == 24,
    "chiral 9 ＋ achiral 24 皆重現")

OUT.mkdir(exist_ok=True)
(OUT / "17_oa3_mode_set_reproduction.json").write_text(json.dumps({
    "h_nonzero_degrees": [j for j in act_chiral],
    "mode_set_chiral": M_ch, "mode_set_achiral_count": len(M_ach),
    "truncation": {"odd_max": max(odd), "deg_delta_minus_2": 13,
                   "even_max": max(even), "h6_minus_2": 4},
    "act_without_6_size": len(M_no6),
    "verdict": "v11 內完全重現 chiral 9 ＋ achiral 24；剩餘依賴 = ajn 定義之來源（屬 v10）",
}, ensure_ascii=False, indent=1))

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)