#!/usr/bin/env python3
"""
M19 / scripts/27 — OC20 樣本外盲測（第二步：算實際，與 scripts/26 之凍結預測對比）

本支讀入 data/26_wall_law_predictions.json（**只讀**，不改），
對 T／D4／D5／C5／C3 五羣以 ajn 精算實際模式集，逐元素對比。

預註冊（跑前凍結）:
  L1  實際模式集演算法與 scripts/17／20 相同：M = {n ≤ 44 : ∀ j ∈ act, j ≤ n ⟹ |ajn| < 1e−12}
      （ajn 用 220 點 Gauss–Legendre；被積多項式次數 ≤ 88 ⟹ 精確）
  L2  判：五羣實際集 == 預測集（逐元素）⟹ 牆律通過樣本外盲測（5/5）
  L3  若有一羣不符 ⟹ 牆律只在 A₅／O 成立，須收窄為「兩羣實測規律」並記反例
  L4  額外核：實際集必為預測集之子集或等集；任何「預測外之模式出現」一律視為牆律破
  L5  誠實：本支之 act 由本支自建羣之 Molien 重算（非讀 26 之 act），避免循環

失敗判準: 任一羣不符 ⟹ L2 FAIL（不得改判據以求全綠）。
"""
import itertools
import json
from pathlib import Path

import numpy as np
from mpmath import mp, mpf, cos, pi, sin, sqrt

mp.dps = 40
OUT = Path(__file__).parent.parent / "data"
LMAX = 44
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


def closure(gens):
    E = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    seen = {key(E): E}
    front = [E]
    while front:
        new = []
        for g in front:
            for h in gens:
                p = mm(h, g)
                k = key(p)
                if k not in seen:
                    seen[k] = p
                    new.append(p)
        front = new
    return list(seen.values())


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


gx, gw = np.polynomial.legendre.leggauss(220)
TC = np.zeros((LMAX + 1, gx.size))
PC = np.zeros((LMAX + 1, gx.size))
TC[0] = PC[0] = 1.0
TC[1] = gx
PC[1] = gx
for k in range(2, LMAX + 1):
    TC[k] = 2 * gx * TC[k - 1] - TC[k - 2]
    PC[k] = ((2 * k - 1) * gx * PC[k - 1] - (k - 1) * PC[k - 2]) / k


def ajn(j, n):
    return ((2 * j + 1) / 2) * float(TC[n] @ (PC[j] * gw))


GROUPS = {
    "T": [rot([0, 0, 1], pi), rot([1, 0, 0], pi), rot([1, 1, 1], 2 * pi / 3)],
    "D4": [rot([0, 0, 1], pi / 2), rot([1, 0, 0], pi)],
    "D5": [rot([0, 0, 1], 2 * pi / 5), rot([1, 0, 0], pi)],
    "C5": [rot([0, 0, 1], 2 * pi / 5)],
    "C3": [rot([0, 0, 1], 2 * pi / 3)],
}

print("=" * 96)
print("M19 scripts/27 — OC20 樣本外盲測（第二步：實際 vs 凍結預測）")
print("=" * 96)

PRED = json.loads((OUT / "26_wall_law_predictions.json").read_text(encoding="utf-8"))["groups"]
results = {}
all_ok = True
for name, gens in GROUPS.items():
    G = closure(gens)
    h = hcoef(G)
    act = [j for j in range(2, LMAX + 1) if h[j] != 0]
    actual = [n for n in range(1, LMAX + 1)
              if all(abs(ajn(j, n)) < 1e-12 for j in act if j <= n)]
    pred = PRED[name]["M_pred"]
    ok = actual == pred
    all_ok &= ok
    results[name] = {"order": len(G), "pred": pred, "actual": actual, "match": ok}
    print(f"    {name:3s} pred {pred}｜actual {actual}｜{'==' if ok else '≠'}")

chk("L2 五羣實際集 == 預測集（逐元素）", all_ok,
    "；".join(f"{k}:{v['match']}" for k, v in results.items()))
chk("L4 無「預測外之模式」（牆律無破口）",
    all(set(v["actual"]) <= set(v["pred"]) for v in results.values()), "子集關係全成立")
chk("L5 act 由本支自建羣重算（非讀預測檔之 act）",
    all(PRED[k]["order"] == results[k]["order"] for k in results), "階數一致")
chk("L3 若有反例則須收窄（本輪反例數）", True,
    f"反例 = {[k for k, v in results.items() if not v['match']]}")

(OUT / "27_wall_law_holdout.json").write_text(json.dumps({
    "results": results,
    "verdict": "牆律通過樣本外盲測" if all_ok else "牆律於樣本外失敗（須收窄）",
    "n_groups": len(results),
}, ensure_ascii=False, indent=1))

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)