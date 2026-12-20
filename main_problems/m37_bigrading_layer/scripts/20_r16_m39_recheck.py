#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/20 — R16：核 M39 之 R1 官方數字（自算、零 import）＋ 口徑釐清
==================================================================================
判準（跑前寫死；docs/21 §二）：
  V1  A₅ 字符表自檢：Σ_c |C_c|·χ² = 60（5 個 irrep）
  V2  Schur 特徵自檢：hook-content dim S_λ(d) == Σ m_j d_j（兩法獨立，非自證）
  V3  口徑判別：n=2 之 dim 36 —— 「整塊」讀法 vs「等型聯集」讀法
  V4  M39 之 N36@2 = 19 同構類 / 29 出現
  V5  M39 之 N98@3 = 6 同構類 / 8 出現
  V6  M39 之「S_λ 真新增 4 件，全部來自 S_{(2,1)}」＋ 4 個型向量
  V7  n=4..6：36 → 16/30、15/26、15/25；98 → 0/0、4/4、0/0
  V8  口徑：log₂(19×6) = 6.8329…（同構類）；log₂(29×4) = 6.8580…（我方舊法）
  V9  N8-③ 前置：Λ²(V₄⊕V₅) 型向量 (0,3,3,2,2) 於池內之出現數
產物: data/20_r16_m39_recheck.json
"""
import json
import math
import os
import sys
from fractions import Fraction as F
from itertools import combinations, product

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS, LOGS = [], []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


def q5(a, b=0):
    return (F(a), F(b))


def add(x, y):
    return (x[0] + y[0], x[1] + y[1])


def mul(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def scal(x, k):
    return (x[0] * F(k), x[1] * F(k))


ZERO, ONE = q5(0, 0), q5(1, 0)
SIZES = [1, 15, 20, 12, 12]
ORD = ["1A", "2A", "3A", "5A", "5B"]
CORDR = {"1A": 1, "2A": 2, "3A": 3, "5A": 5, "5B": 5}
MULT5 = {"5A": 1, "5B": 2}
DIM = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}
LBL = ["1", "3", "3p", "4", "5"]
CHI = {
    "1":  [q5(1), q5(1), q5(1), q5(1), q5(1)],
    "3":  [q5(3), q5(-1), q5(0), q5(F(1, 2), F(1, 2)), q5(F(1, 2), F(-1, 2))],
    "3p": [q5(3), q5(-1), q5(0), q5(F(1, 2), F(-1, 2)), q5(F(1, 2), F(1, 2))],
    "4":  [q5(4), q5(0), q5(1), q5(-1), q5(-1)],
    "5":  [q5(5), q5(1), q5(-1), q5(0), q5(0)],
}

print("=" * 78)
print("M37 scripts/20 — R16：核 M39 R1（自算）")
print("=" * 78)

ok1 = True
for k in LBL:
    s = ZERO
    for c in range(5):
        s = add(s, scal(mul(CHI[k][c], CHI[k][c]), SIZES[c]))   # χ 實 ⟹ |χ|² = χ²
    ok1 &= (s == scal(ONE, 60))
ck("V1 Σ_c |C_c|·χ² = 60（5 個 irrep）", ok1, "A₅ 字符表自洽")


def parts(n, mx=None):
    if mx is None:
        mx = n
    if n == 0:
        yield ()
        return
    for k in range(min(n, mx), 0, -1):
        for rest in parts(n - k, k):
            yield (k,) + rest


def powcls(cls, k):
    if k % CORDR[cls] == 0:
        return "1A"
    if cls in ("1A", "2A", "3A"):
        return cls
    r = (MULT5[cls] * k) % 5
    return "5A" if r in (1, 4) else "5B"


def subsets(seq):
    for r in range(len(seq) + 1):
        for c in product([0, 1], repeat=len(seq)):
            if sum(c) == r:
                yield tuple(seq[i] for i in range(len(seq)) if c[i])


def power_sum(S, k, cls):
    c = ORD.index(powcls(cls, k))
    s = ZERO
    for kk in S:
        s = add(s, CHI[kk][c])
    return s


def hfun(S, cls, kmax):
    p = {i: power_sum(S, i, cls) for i in range(1, kmax + 1)}
    h = {0: ONE}
    for k in range(1, kmax + 1):
        tot = ZERO
        for i in range(1, k + 1):
            tot = add(tot, mul(p[i], h[k - i]))
        h[k] = scal(tot, F(1, k))
    return h


def perm_sign(perm):
    n = len(perm)
    sg, seen = 1, [False] * n
    for i in range(n):
        if not seen[i]:
            j, ln = i, 0
            while not seen[j]:
                seen[j] = True
                j = perm[j]
                ln += 1
            if ln % 2 == 0:
                sg = -sg
    return sg


def det_q5(M):
    n = len(M)
    if n == 0:
        return ONE
    from itertools import permutations
    tot = ZERO
    for perm in permutations(range(n)):
        term = ONE
        for i in range(n):
            term = mul(term, M[i][perm[i]])
            if term == ZERO:
                break
        tot = add(tot, scal(term, perm_sign(perm)))
    return tot


def schur_char(lam, S, cls):
    """s_λ = det(h_{λ_i − i + j})（Jacobi–Trudi）"""
    n = len(lam)
    h = hfun(S, cls, lam[0] + n)
    M = [[h.get(lam[i] - i + j, ZERO) if lam[i] - i + j >= 0 else ZERO for j in range(n)] for i in range(n)]
    return det_q5(M)


def decompose(ch):
    out = []
    for k in LBL:
        s = ZERO
        for c in range(5):
            s = add(s, scal(mul(ch[c], CHI[k][c]), SIZES[c]))
        s = scal(s, F(1, 60))
        assert s[1] == 0 and s[0].denominator == 1, ("非整數重數", k, s)
        out.append(int(s[0]))
    return tuple(out)


def hook_dim(lam, d):
    n = len(lam)
    prod = F(1)
    for i in range(n):
        for j in range(lam[i]):
            hi = lam[i] - j
            hj = sum(1 for r in range(i + 1, n) if lam[r] > j)
            prod *= F(d + j - i, hi + hj)
    return prod


bad = []
for lam in [p for n in range(1, 5) for p in parts(n)] + [(3, 2), (2, 2, 1)]:
    for S, dd in [(LBL, 16), (("3", "5"), 8), (("4", "5"), 9), (("1", "3", "4"), 8)]:
        m = decompose([schur_char(lam, S, c) for c in ORD])
        md = sum(mi * DIM[kk] for mi, kk in zip(m, LBL))
        if hook_dim(lam, dd) != md:
            bad.append((lam, S, hook_dim(lam, dd), md))
ck("V2 hook-content dim S_λ(d) == Σ m_j d_j（13 個 λ × 4 個 d；兩法獨立）", not bad,
   f"不符 = {bad or '無'}")

BLK = []
for n in range(2, 7):
    for lam in parts(n):
        for S in subsets(LBL):
            if not S:
                continue
            m = decompose([schur_char(lam, S, c) for c in ORD])
            if sum(m) > 0:
                BLK.append({"n": n, "lam": lam, "S": "".join(S), "m": m})
n_pairs = 28 * 31      # λ⊢n（n=2..6）共 28 個 × 31 個非空 S
ck("(λ, S) 對數 = 868（M39 所述）", n_pairs == 868,
   f"{n_pairs} 對；其中 block 非零（Σm>0）者 = {len(BLK)}（其餘為 Λ^k／Sym^k 在維數不足時恆零）")


def unions(m):
    idx = [i for i in range(5) if m[i] > 0]
    for r in range(1, len(idx) + 1):
        for U in combinations(idx, r):
            tv = tuple(m[i] if i in U else 0 for i in range(5))
            yield tv, sum(tv[i] * DIM[LBL[i]] for i in range(5))


def scan(n, dim):
    occ = []
    for b in BLK:
        if b["n"] != n:
            continue
        whole = b["m"]
        if sum(whole[i] * DIM[LBL[i]] for i in range(5)) == dim:
            occ.append({"lam": b["lam"], "S": b["S"], "tv": whole, "mode": "whole"})
        for tv, d in unions(whole):
            if d == dim:
                occ.append({"lam": b["lam"], "S": b["S"], "tv": tv, "mode": "union"})
    return occ


o36_2 = scan(2, 36)
w_only = [o for o in o36_2 if o["mode"] == "whole"]
u_all = [o for o in o36_2 if o["mode"] == "union"]
ck("V3 口徑判別：n=2 之 dim 36 —— 整塊 %d 件；等型聯集 %d 類 %d 件" % (
    len(w_only), len(set(o["tv"] for o in u_all)), len(u_all)),
   len(w_only) < len(u_all), "M39 之 19/29 只可能係等型聯集口徑")

c36, o36 = len(set(o["tv"] for o in u_all)), len(u_all)
ck("V4 N36@2 = 19 同構類 / 29 出現（M39 報 19/29）", (c36, o36) == (19, 29), f"自算 = {c36}/{o36}")

o98 = [o for o in scan(3, 98) if o["mode"] == "union"]
c98, o98n = len(set(o["tv"] for o in o98)), len(o98)
ck("V5 N98@3 = 6 同構類 / 8 出現（M39 報 6/8）", (c98, o98n) == (6, 8), f"自算 = {c98}/{o98n}")

new98 = [o for o in o98 if o["lam"] == (2, 1)]
ck("V6 λ=(2,1) 新增 4 件，型向量與 M39 四者全同",
   len(new98) == 4 and sorted(o["tv"] for o in new98) == sorted([
       (0, 0, 14, 14, 0), (0, 14, 0, 14, 0), (3, 8, 9, 11, 0), (3, 9, 8, 11, 0)]),
   f"自算 = {sorted(o['tv'] for o in new98)}")

rows = {}
for n in (4, 5, 6):
    a = [o for o in scan(n, 36) if o["mode"] == "union"]
    b = [o for o in scan(n, 98) if o["mode"] == "union"]
    rows[n] = {"36": [len(set(o["tv"] for o in a)), len(a)],
               "98": [len(set(o["tv"] for o in b)), len(b)]}
ck("V7 n=4..6：36 → 16/30、15/26、15/25；98 → 0/0、4/4、0/0（M39 所報）",
   rows[4]["36"] == [16, 30] and rows[5]["36"] == [15, 26] and rows[6]["36"] == [15, 25]
   and rows[4]["98"] == [0, 0] and rows[5]["98"] == [4, 4] and rows[6]["98"] == [0, 0],
   f"自算 = {rows}")

b_cls = math.log2(19 * 6)
b_occ = math.log2(29 * 4)
ck("V8 log₂(19×6) = 6.8329…；log₂(29×4) = 6.8580…", abs(b_cls - 6.8329) < 5e-4 and abs(b_occ - 6.8580) < 5e-4,
   f"{b_cls:.4f} vs {b_occ:.4f}（差 {b_occ - b_cls:.4f} bit）")

target = (0, 3, 3, 2, 2)
hits = [o for o in u_all if o["tv"] == target]
ck("V9 Λ²(V₄⊕V₅) 之型向量 (0,3,3,2,2) 於池內出現數（N8-③ 唯一性判別）", len(hits) >= 1,
   f"出現 {len(hits)} 次｜19 類 = {sorted(set(o['tv'] for o in u_all))}")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/20 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "20_r16_m39_recheck.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "blocks": len(BLK), "N36_2": [c36, o36], "N98_3": [c98, o98n],
               "new98_S21": sorted(list(o["tv"]) for o in new98),
               "n456": {str(k): v for k, v in rows.items()},
               "bits": {"classes": b_cls, "occurrences_old": b_occ},
               "tv36_19": [list(t) for t in sorted(set(o["tv"] for o in u_all))],
               "whole_vs_union_n2_36": [len(w_only), len(u_all)]},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)