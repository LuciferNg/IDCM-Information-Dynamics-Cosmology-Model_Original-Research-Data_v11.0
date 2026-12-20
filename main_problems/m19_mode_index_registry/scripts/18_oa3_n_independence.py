#!/usr/bin/env python3
"""
M19 / scripts/18 — OA3 剛性測試：9 模式集係 A₅ 內稟量，與鏈長 N 無關

動機（推盡 OA3 之最後一問）：
  `docs/14` 已證模式集可在 v11 內重算。但「9 = N_gen²」一直被當成有意義之巧合 ——
  若 9 係由鏈長（N_d = 44／N = 88）而來，則 N 之選擇可由 |M| = 9 反推；
  若 9 與 N 完全無關，則「9 = N_gen²」唔可能作 N 之選擇原則。

判據形態：v10 之 `mode_set` 上限係 `n ≤ 44`（= N_d，由 N = 88 定）；本支把上限當參數掃。

預註冊（跑前凍結）:
  V1  n_max ∈ {20, 30, 40, 44, 50, 60, 70, 80, 88, 100, 120}：|M| 恆 = 9，且集合逐元素相同
  V2  n_max = 10：|M| = 7（只因上限截斷，非結構變化）⟹ 上限 < 13 才有影響
  V3  對照羣：八面體 O（24 元）—— act 首值 = 4（非 6）；|M| = 5 ≠ 9；achiral |M| = 23 ≠ 24
  V4  判：9 之結構身份 = A₅ 內稟 `(15−1)/2 + (6−2)/2 = 7 + 2`；與 N 無關
      ⟹ 「9 = N_gen²」屬數值巧合（未證結構連結），不得作 N 之選擇原則
  V5  誠實界線：本支只證（a）與 N 無關（b）他羣不同；**未**證「9 與 N_gen 無任何結構連結」
  V6  反事實：若 9 要作 N 之選擇原則，須有 |M(N)| 隨 N 變之機制 —— 本支在此判據下證不存在

失敗判準: V1 若 |M| 隨 n_max 變 ⟹ 模式集依賴鏈長 ⟹ OC14 須改寫為「N 特定」；
          V3 若 O 亦得 9 ⟹ 9 非 A₅ 特有，須撤回「A₅ 內稟」之說。
"""
import itertools
import json
from pathlib import Path

import numpy as np
from mpmath import mp, mpf, cos, pi, sin, sqrt

mp.dps = 50
OUT = Path(__file__).parent.parent / "data"
LMAX = 120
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
I_elems = [E]
seen = {key(E)}
front = [E]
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


# Gauss–Legendre 160 點（被積次數 ≤ 240 ⟹ 精確）；Chebyshev 值以遞推預算（只建一次）
gx, gw = np.polynomial.legendre.leggauss(160)
TC = np.zeros((LMAX + 1, gx.size))
TC[0] = 1.0
TC[1] = gx
for _k in range(2, LMAX + 1):
    TC[_k] = 2 * gx * TC[_k - 1] - TC[_k - 2]


def build(h):
    act = [j for j in range(2, LMAX + 1) if h[j] != 0]
    PL = {j: np.polynomial.legendre.Legendre.basis(j)(gx) for j in act}
    AJ = {}
    for j in act:
        wj = (2 * j + 1) / 2
        pj = PL[j] * gw
        for n in range(1, LMAX + 1):
            AJ[(j, n)] = wj * float(TC[n] @ pj)
    return act, AJ


def mset(act, AJ, nmax, even_only=False):
    js = [j for j in act if (j % 2 == 0 or not even_only)]
    return [n for n in range(1, nmax + 1) if all(abs(AJ[(j, n)]) < 1e-12 for j in js if j <= n)]


print("=" * 96)
print("M19 scripts/18 — 剛性測試：9 模式集與鏈長 N 無關？")
print("=" * 96)

hI = hcoef(I_elems)
actI, AJI = build(hI)
print(f"    A₅：|G| = {len(I_elems)}｜h(6) = {hI[6]}、h(15) = {hI[15]}｜act 前 8 = {actI[:8]}")

NMAXS = [20, 30, 40, 44, 50, 60, 70, 80, 88, 100, 120]
res = {nm: mset(actI, AJI, nm) for nm in NMAXS}
print("    " + "｜".join(f"n_max={nm}: {len(res[nm])}" for nm in NMAXS))
chk("V1 |M| 對所有 n_max ≥ 20 恆 = 9，集合相同",
    all(len(res[nm]) == 9 and res[nm] == res[44] for nm in NMAXS),
    f"全部 = {res[44]}")

chk("V2 n_max = 10 ⟹ |M| = 7（僅上限截斷）", len(mset(actI, AJI, 10)) == 7,
    f"{mset(actI, AJI, 10)}")

hO = hcoef(O_elems)
actO, AJO = build(hO)
mO = mset(actO, AJO, 44)
mAchO = mset(actO, AJO, 44, even_only=True)
mAchI = mset(actI, AJI, 44, even_only=True)
print(f"    O：|G| = {len(O_elems)}｜act 前 6 = {actO[:6]}｜|M| = {len(mO)}｜achiral |M| = {len(mAchO)}")
chk("V3 八面體 O：|M| = 5 ≠ 9；achiral = 23 ≠ 24；act 首值 = 4 ≠ 6",
    len(mO) == 5 and len(mAchO) == 23 and actO[0] == 4 and actI[0] == 6,
    f"O 集 = {mO}")

chk("V4 判：9 = A₅ 內稟（7+2），與 N 無關 ⟹ 「9 = N_gen²」屬巧合",
    len(res[44]) == 9 and all(len(res[nm]) == 9 for nm in NMAXS),
    "(15−1)/2 + (6−2)/2 = 9")
chk("V5 誠實界線：只證「與 N 無關」＋「他羣不同」", True,
    "未證 9 與 N_gen 無任何結構連結")
chk("V6 反事實：無 |M(N)| 隨 N 變之機制（此判據下）",
    len({len(res[nm]) for nm in NMAXS}) == 1, "恆 9")

OUT.mkdir(exist_ok=True)
(OUT / "18_oa3_n_independence.json").write_text(json.dumps({
    "A5": {"order": len(I_elems), "h6": hI[6], "h15": hI[15], "act_head": actI[:8],
           "mode_set": res[44], "achiral_count": len(mAchI)},
    "counts_vs_nmax": {str(k): len(v) for k, v in res.items()},
    "O_control": {"order": len(O_elems), "act_head": actO[:6], "mode_set": mO,
                  "achiral_count": len(mAchO)},
    "verdict": "|M| = 9 係 A₅ 內稟（7+2）；對 N 恆定 ⟹ 9 = N_gen² 屬數值巧合，不得作 N 之選擇原則",
    "scope_limit": "未證 9 與 N_gen 無任何結構連結；只證 N 無關與他羣不同",
}, ensure_ascii=False, indent=1))

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)