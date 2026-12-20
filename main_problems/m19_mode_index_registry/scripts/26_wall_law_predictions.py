#!/usr/bin/env python3
"""
M19 / scripts/26 — OC20 樣本外盲測（第一步：**只**產生預測，唔計實際）

動機：
  OC20（牆律 M = {n : n < wall_parity}）係由 A₅ 與 O 兩羣歸納而來；
  要過「樣本外盲測」硬測，必須用**未參與歸納**之羣，且**先寫死預測**再算實際。

本支只做第一步：
  對 T（四面體 12 元）、D4（8 元）、D5（10 元）、C5（5 元）、C3（3 元）
  計 Molien h(j) ⟹ 兩道牆 ⟹ 預測模式集（逐元素列出）
  產物寫入 data/26_wall_law_predictions.json，**不含任何實際模式集**

預註冊（跑前凍結）:
  K1  牆定義：wall_p = min{ j ≥ 2 : h(j) ≠ 0, j ≡ p (mod 2) }（無則記 None）
  K2  預測：M_pred = { n ∈ [1,44] : wall_{n mod 2} is None or n < wall_{n mod 2} }
  K3  預測值（本支輸出，唔得事後改）：逐羣列 |M_pred| 與元素
  K4  若某羣之 h(j) 全零（如 C3、C5 之部分），則該奇偶性無牆 ⟹ 該奇偶模全活
  K5  本支**不**報任何實際模式集；實際計算屬 scripts/27

失敗判準: 本支只產生預測；若產物含 actual 欄 ⟹ 預註冊失效，須重做。
"""
import itertools
import json
from pathlib import Path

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


GROUPS = {
    "T": [rot([0, 0, 1], pi), rot([1, 0, 0], pi), rot([1, 1, 1], 2 * pi / 3)],
    "D4": [rot([0, 0, 1], pi / 2), rot([1, 0, 0], pi)],
    "D5": [rot([0, 0, 1], 2 * pi / 5), rot([1, 0, 0], pi)],
    "C5": [rot([0, 0, 1], 2 * pi / 5)],
    "C3": [rot([0, 0, 1], 2 * pi / 3)],
}

print("=" * 96)
print("M19 scripts/26 — OC20 樣本外盲測（第一步：只出預測）")
print("=" * 96)

pred = {}
for name, gens in GROUPS.items():
    G = closure(gens)
    h = hcoef(G)
    walls = {}
    for p in (0, 1):
        cand = [j for j in range(2, LMAX + 1) if h[j] != 0 and j % 2 == p]
        walls[p] = min(cand) if cand else None
    M = [n for n in range(1, LMAX + 1) if walls[n % 2] is None or n < walls[n % 2]]
    act = [j for j in range(2, LMAX + 1) if h[j] != 0]
    pred[name] = {"order": len(G), "walls": walls, "act_head": act[:6],
                  "M_pred": M, "n_pred": len(M)}
    print(f"    {name:3s} |G|={len(G):3d}｜牆 偶 {walls[0]}、奇 {walls[1]}｜|M_pred| = {len(M)}")
    print(f"         M_pred = {M}")

OUT.mkdir(exist_ok=True)
(OUT / "26_wall_law_predictions.json").write_text(json.dumps({
    "note": "本檔只含預測；實際模式集由 scripts/27 計算，禁止事後修改本檔",
    "groups": pred,
}, ensure_ascii=False, indent=1))

chk("K3 五羣預測已寫死（產物不含 actual 欄）",
    all("actual" not in v and "M_actual" not in v for v in pred.values()), "5 羣")
chk("K4 無牆之奇偶性處理已標明（None ⟹ 該奇偶全活）",
    all(isinstance(v["walls"][p], (int, type(None))) for v in pred.values() for p in (0, 1)), "ok")
chk("K1/K2 預測數 = 五", len(pred) == 5, f"{sorted(pred)}")

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)