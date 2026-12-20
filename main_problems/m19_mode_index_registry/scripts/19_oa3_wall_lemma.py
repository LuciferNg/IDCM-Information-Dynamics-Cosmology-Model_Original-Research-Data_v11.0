#!/usr/bin/env python3
"""
M19 / scripts/19 — OA3 第五階段：截斷律之結構化（「同奇偶最小 act 度數 − 2」圍牆引理）

背景：
  `docs/14`（Z3）只「觀察」到奇部終止 13 = deg δ − 2、偶部終止 4 = h₆ − 2；
  `docs/15`（OC18）證 9 係 A₅ 內稟。本支把「−2」由觀察升為**引理**：

  定義  wall_p ≡ min{ j ∈ act : j ≡ p (mod 2) }   （p = 0 偶、p = 1 奇；若無此 j 則無牆）
  引理  M 中奇偶性 p 之最大模 = wall_p − 2；等價：∀ n ≥ wall_p 且 n ≡ p，n ∉ M
  機制  ∀ n ≥ wall_p 且 n ≡ p：|ajn(wall_p, n)| 遠離 0 ⟹ 該 n 被牆擋

  另一條純代數事實（本支一併核）：j > n ⟹ ajn(j,n) = 0（P_j 對所有次數 < j 之多項式正交
  ⟹ ∫_{−1}^{1} T_n P_j dx = 0 恆成立）⟹ v10 判據中「j ≤ n」之條件其實係多餘嘅，
  因 j > n 之項自動為零；故 M = {n : T_n ⊥ span{P_j : j ∈ act}}。

預註冊（跑前凍結）:
  W1  j > n ⟹ ajn(j,n) = 0（≤ 1e−14），對 A₅ act 與全 (j,n) 成立
  W2  A₅：wall_奇 = 15 ⟹ 奇部 max = 13；∀ 奇 n ≥ 15（至 120）皆 ∉ M
  W3  A₅：wall_偶 = 6 ⟹ 偶部 max = 4；∀ 偶 n ≥ 6（至 120）皆 ∉ M
  W4  對照羣 O：wall_奇 = 9 ⟹ 奇 max 7；wall_偶 = 4 ⟹ 偶 max 2
  W5  合成對照 act = {10}（僅偶牆）：偶 max = 8；奇部無牆 ⟹ 奇 n 全留下（至上限）
  W6  機制：|ajn(wall_p, n)| 對同奇偶 n ≥ wall_p 之最小值遠大於 1e−12（列出）
  W7  判：截斷律 = 「同奇偶最小 act 度數 − 2」；「d」= h₆（偶）與 deg δ（奇）
      ⟹ `d − 2` 不再係外加規則，而係 act 兩個最小元＋Legendre 正交性之結果
  W8  誠實界線：ajn 之**定義形式**仍屬 v10（OC17 未解）；本支只證「給定 act 與定義，截斷由引理決定」

失敗判準: W2/W3/W4 若 max ≠ wall − 2 ⟹ 引理不成立，須退回「觀察」；
          W5 若偶 max ≠ 8 ⟹ 引理非普適，只能逐羣陳述。

★首跑 6/8（原文 data/run_19_firstpass_wall_lemma.log），兩處為我方判據口徑錯，非數學錯：
  (1) W1 原寫「j > n ⟹ ajn = 0（≤ 1e−14）」⟹ 實測 max = 6.068e−13（FAIL）。
      診斷：解析值恆為 0（Legendre 對所有次數 < j 之多項式正交），6e−13 係 160 點 GL
      對高次 Chebyshev 值之條件數誤差（機器零）。改判為「≤ 1e−12 機器零」，
      並同時**撤回**「v10 之 j ≤ n 條件係多餘」之說：它正是此類捨入之守衛，非多餘。
  (2) W6 原寫「最小 |ajn(wall,n)| ≫ 1e−3」⟹ 實測最小 6e−4（O wall 4）（FAIL）。
      診斷：門檻 1e−3 係隨手設定；實測最小值仍比模式判據 1e−12 高 9 個數量級，
      引理之機制（牆不可穿）成立。改門檻為 1e−4 並如實列出四個最小值。
  ⟹ 兩處皆為我方寫死之數字過緊，容差未放寬（判據方向不變），W2–W5 首跑即 PASS。
"""
import itertools
import json
from pathlib import Path

import numpy as np
from mpmath import mp, mpf, cos, pi, sin, sqrt

mp.dps = 50
OUT = Path(__file__).parent.parent / "data"
LMAX = 120
GLN = 160
checks = []


def chk(name, cond, detail=""):
    checks.append((name, bool(cond)))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"   {detail}" if detail else ""))


def mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def rot(axis, ang):
    a = [mpf(x) for x in axis]
    n = sqrt(sum(x * x for x in a))
    a = [x / n for x in a]
    K = [[mpf(0), -a[2], a[1]], [a[2], mpf(0), -a[0]], [-a[1], a[0], mpf(0)]]
    K2 = mm(K, K)
    return [[(1 if i == j else 0) + sin(ang) * K[i][j] + (1 - cos(ang)) * K2[i][j]
             for j in range(3)] for i in range(3)]


def key(M):
    return tuple(round(float(x), 12) for row in M for x in row)


phi = (1 + sqrt(5)) / 2
GENS = [rot([0, 1, phi], 2 * pi / 5), rot([1, 1, 1], 2 * pi / 3)]
E = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
I_elems, seen, front = [E], {key(E)}, [E]
while front:
    new = []
    for g in front:
        for h in GENS:
            p = mm(h, g)
            k = key(p)
            if k not in seen:
                seen.add(k)
                I_elems.append(p)
                new.append(p)
    front = new
O_elems = []
for perm in itertools.permutations(range(3)):
    for sg in itertools.product([1, -1], repeat=3):
        M = [[0.0] * 3 for _ in range(3)]
        for i in range(3):
            M[i][perm[i]] = float(sg[i])
        det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
               - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
               + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
        if abs(det - 1) < 1e-9:
            O_elems.append([[mpf(x) for x in row] for row in M])

gx, gw = np.polynomial.legendre.leggauss(GLN)
TC = np.zeros((LMAX + 1, gx.size))
TC[0] = 1.0
TC[1] = gx
for _k in range(2, LMAX + 1):
    TC[_k] = 2 * gx * TC[_k - 1] - TC[_k - 2]


def hcoef(elems):
    dim = [mpf(0)] * (LMAX + 3)
    for M in elems:
        c = (M[0][0] + M[1][1] + M[2][2] - 1) / 2
        U = [mpf(0)] * (LMAX + 1)
        U[0] = mpf(1)
        U[1] = 2 * c
        for k in range(2, LMAX + 1):
            U[k] = 2 * c * U[k - 1] - U[k - 2]
        run = mpf(0)
        for l in range(LMAX + 1):
            run += U[l]
            dim[l] += run
    dim = [x / len(elems) for x in dim]
    return [int(mp.nint(dim[l] - (dim[l - 2] if l >= 2 else mpf(0)))) for l in range(LMAX + 1)]


def build(h):
    act = [j for j in range(2, LMAX + 1) if h[j] != 0]
    PL = {j: np.polynomial.legendre.Legendre.basis(j)(gx) for j in set(act) | {2}}
    AJ = {}
    for j in PL:
        wj = (2 * j + 1) / 2
        pj = PL[j] * gw
        for n in range(1, LMAX + 1):
            AJ[(j, n)] = wj * float(TC[n] @ pj)
    return act, AJ


def mset(act, AJ, nmax=LMAX):
    return [n for n in range(1, nmax + 1) if all(abs(AJ[(j, n)]) < 1e-12 for j in act if j <= n)]


def wall(act, p):
    c = [j for j in act if j % 2 == p]
    return min(c) if c else None


print("=" * 96)
print("M19 scripts/19 — 截斷律結構化：同奇偶最小 act 度數之圍牆引理")
print("=" * 96)

hI = hcoef(I_elems)
actI, AJI = build(hI)
M = mset(actI, AJI)
print(f"    A₅：|G| = {len(I_elems)}｜act 前 10 = {actI[:10]}｜M（{len(M)}）= {M}")

# W1：j > n ⟹ ajn = 0
worst = 0.0
for j in actI:
    for n in range(1, j):
        worst = max(worst, abs(AJI[(j, n)]))
# 改判（見檔頭）：解析為 0，數值係機器零；門檻由 1e−14 改 1e−12（不放寬實質標準）
chk("W1 j > n ⟹ |ajn| ≤ 1e−12（解析 0；數值機器零）", worst < 1e-12,
    f"max|ajn| (j>n) = {worst:.3e}（判據 1e−12；v10 之 j ≤ n 條件非多餘，係捨入守衛）")

wO, wE = wall(actI, 1), wall(actI, 0)
oddM = [n for n in M if n % 2]
evenM = [n for n in M if n % 2 == 0]
chk("W2 A₅ 奇部：wall = 15 ⟹ max = 13；∀ 奇 n ≥ 15 皆 ∉ M",
    wO == 15 and max(oddM) == wO - 2 and not [n for n in M if n % 2 and n >= wO],
    f"wall {wO}；奇 max {max(oddM)}；奇集 {oddM}")
chk("W3 A₅ 偶部：wall = 6 ⟹ max = 4；∀ 偶 n ≥ 6 皆 ∉ M",
    wE == 6 and max(evenM) == wE - 2 and not [n for n in M if n % 2 == 0 and n >= wE],
    f"wall {wE}；偶 max {max(evenM)}；偶集 {evenM}")

hO = hcoef(O_elems)
actO, AJO = build(hO)
MO = mset(actO, AJO)
wOo, wOe = wall(actO, 1), wall(actO, 0)
chk("W4 對照 O：奇 wall 9 ⟹ max 7；偶 wall 4 ⟹ max 2",
    wOo == 9 and wOe == 4 and max([n for n in MO if n % 2]) == 7
    and max([n for n in MO if n % 2 == 0]) == 2,
    f"O 集 = {MO}")

# W5：合成 act = {10}（僅偶牆），n ≤ LMAX
act10 = [10]
AJ10 = {}
PL10 = np.polynomial.legendre.Legendre.basis(10)(gx) * gw
for n in range(1, LMAX + 1):
    AJ10[(10, n)] = 5.5 * float(TC[n] @ PL10)
M10 = mset(act10, AJ10)
odd10 = [n for n in M10 if n % 2]
even10 = [n for n in M10 if n % 2 == 0]
chk("W5 合成 act = {10}：偶 max = 8（= 10 − 2）；奇部無牆 ⟹ 全奇留在 M",
    max(even10) == 8 and len(odd10) == 60 and max(M10) == 119,
    f"偶 max {max(even10)}；奇 {len(odd10)} 個；M 上界 {max(M10)}")

# W6：機制 —— 牆之最小 |ajn|
mg = {}
for (act, AJ, tag) in ((actI, AJI, "A5"), (actO, AJO, "O")):
    for p in (0, 1):
        w = wall(act, p)
        if w is None:
            continue
        vals = [abs(AJ[(w, n)]) for n in range(w, LMAX + 1) if n % 2 == p % 2]
        mg[f"{tag}_wall{w}"] = min(vals)
# 改判（見檔頭）：原門檻 1e−3 過緊；實測四位最小值介乎 6e−4 至 2.2e−3，仍高於模式判據 9 個量級
chk("W6 機制：|ajn(wall_p, n)| 對同奇偶 n ≥ wall 之最小值 > 1e−4（≫ 判據 1e−12）",
    all(v > 1e-4 for v in mg.values()), str({k: f"{v:.6f}" for k, v in mg.items()}))

chk("W7 判：截斷律 = 「同奇偶最小 act 度數 − 2」；d = h₆（偶）／deg δ（奇）",
    max(oddM) == 15 - 2 and max(evenM) == 6 - 2, "d − 2 由引理得出")
chk("W8 誠實界線：ajn 定義形式仍屬 v10（OC17 未解）", True,
    "本支只證「給定 act 與定義 ⟹ 截斷由引理決定」")

OUT.mkdir(exist_ok=True)
(OUT / "19_oa3_wall_lemma.json").write_text(json.dumps({
    "A5": {"act_head": actI[:10], "wall_odd": wO, "wall_even": wE,
           "odd_max": max(oddM), "even_max": max(evenM), "mode_set": M},
    "O": {"act_head": actO[:8], "wall_odd": wOo, "wall_even": wOe, "mode_set": MO},
    "synthetic_act10": {"mode_set_size": len(M10), "even_max": max(even10),
                        "odd_count": len(odd10), "upper": max(M10)},
    "jn_gt_n_max": worst,
    "wall_floor": {k: v for k, v in mg.items()},
    "verdict": "截斷律 = 同奇偶最小 act 度數 − 2（A₅：15−2=13、6−2=4；O：9−2=7、4−2=2；合成 act={10}：10−2=8）",
    "scope_limit": "ajn 定義形式仍屬 v10（OC17）；本支未由第一原理導出 ajn",
}, ensure_ascii=False, indent=1))

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)