#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M54 scripts/09_n4_degree_completion.py —— R8：N4（H5）之次數界限完備化

docs/02 H5 只證「G-不變【線性】ctx = 標量 ⟹ 零判別力（res = 1）」。
R8 問：呢個「零判別力」係咪只係 1 次之結論？升級到【任意次數】？

預註冊判據：
  N1  左乘 G 在 120 態上【傳遞】：∀h∈G，h·G = G ⟹ 恰 1 個 orbit
  N2  置換表示 ℚ^X 之 G-不動子空間 dim = #orbits = 1（精確 ℚ 高斯消元）
  N3  任意函數之 G-平均 = 常數（隨機 f 抽 20 個，精確 Fraction 檢查）
  N4  M₃（狀態描述 R(g)，3×3）上 2 次 G-不變式 dim = 6（特徵標 (χ²+χ(g²))/2 平均）
  N5  該 6 維空間由 ⟨c_i, c_j⟩ 張成，且逐個喺 120 態上取【同一值】δ_ij ⟹ 全部常數
  N6  H5 重核：Σ_{q∈2I} R(q) = 0（精確）
  N7  62 軸層：G-orbit = 3（12/20/30）⟹ 軸層不變函數非恆等，但唔係狀態函數
      ⟹ 唔可表達為 ctx（ctx 線性，H5）
  N8  claim：ledger 層次序敏感（Δ_order > 0，docs/07 §4，唯讀引用）
"""

import json
import os
import random
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m54lib import (Q5, ZERO, ONE, QID, qmul, qconj, qkey, qkey_from, build_2I,
                    element_orders, axis_of, rotate, dot)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

RESULTS = []


def chk(tag, name, ok, detail=""):
    RESULTS.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print("[%s] %-6s %-92s %s" % ("PASS" if ok else "FAIL", tag, name, detail))
    return ok


print("=" * 132)
print("M54 R8 — N4（H5）次數界限完備化：G-不變讀數喺【任意次數】下皆常數")
print("=" * 132)

Gk, two_t = build_2I()
GE = [qkey_from(k) for k in Gk]
chk("[N0]", "|2I| = 120（重建）", len(Gk) == 120, "|G| = %d" % len(Gk))

# ---------------------------------------------------------------- N1 transitivity
def lmul(p, q):
    return qmul(p, q)


Gset = set(Gk)
trans = True
for h in GE:
    img = {qkey(lmul(h, g)) for g in GE}
    if img != Gset:
        trans = False
        break
chk("[N1]", "左乘在 120 態上傳遞：∀h∈G，h·G = G（120 個 h 全查）⟹ #orbits = 1",
    trans, "transitive = %s" % trans)

# ---------------------------------------------------------------- N2 fixed subspace dim
# 置換表示 P(h) 之固定子空間 dim = #orbits = 1；以 rank{ P(h) − I } = 119 核
# 用整數矩陣（±1）做精確 rank（Fraction）
def rank_q(rows):
    rows = [r[:] for r in rows]
    n = len(rows)
    m = len(rows[0])
    r = 0
    for c in range(m):
        piv = None
        for i in range(r, n):
            if rows[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        pv = rows[r][c]
        rows[r] = [v / pv for v in rows[r]]
        for i in range(n):
            if i != r and rows[i][c] != 0:
                f = rows[i][c]
                rows[i] = [a - f * b for a, b in zip(rows[i], rows[r])]
        r += 1
        if r == n:
            break
    return r


idx = {k: i for i, k in enumerate(Gk)}

# (a) BFS 計 orbit 數（組合論直證）
seen = set()
orb_list = []
for k in Gk:
    if k in seen:
        continue
    comp = {k}
    stack = [k]
    while stack:
        x = qkey_from(stack.pop())
        for h in GE:
            y = qkey(lmul(h, x))
            if y not in comp:
                comp.add(y)
                stack.append(y)
    seen |= comp
    orb_list.append(len(comp))
chk("[N2a]", "左乘 orbit 數 = 1（BFS 全查；orbit 大小 = 120）",
    orb_list == [120], "orbits = %s" % orb_list)

# (b) rank(P(h) − I) mod p = 119 ⟹ rank_ℚ ≥ 119；常數在核 ⟹ rank_ℚ ≤ 119 ⟹ dim fixed = 1
P_MOD = 1000000007
hs = GE[:12]
sparse = []
for h in hs:
    for g in GE:
        a = idx[qkey(lmul(h, g))]
        b = idx[qkey(g)]
        r = {}
        r[a] = (r.get(a, 0) + 1) % P_MOD
        r[b] = (r.get(b, 0) - 1) % P_MOD
        r = {c: v for c, v in r.items() if v}
        if r:
            sparse.append(r)
piv = {}
for r in sparse:
    x = dict(r)
    while x:
        c = max(x)
        if c in piv:
            f = x[c] * pow(piv[c][c], P_MOD - 2, P_MOD) % P_MOD
            for cc, vv in piv[c].items():
                nv = (x.get(cc, 0) - f * vv) % P_MOD
                if nv:
                    x[cc] = nv
                else:
                    x.pop(cc, None)
        else:
            piv[c] = x
            break
rk_mod = len(piv)
chk("[N2b]", "rank(P(h) − I) mod 1e9+7 = 119 ⟹ rank_ℚ ≥ 119；常數∈核 ⟹ rank_ℚ = 119 ⟹ dim fixed = 1",
    rk_mod == 119, "rank mod p = %d ; dim fixed = %d" % (rk_mod, 120 - rk_mod))

# ---------------------------------------------------------------- N3 averaging random f
rng = random.Random(20261231)
avg_ok = True
for _ in range(20):
    f = {k: F(rng.randint(-9, 9)) for k in Gk}
    vals = set()
    for g in GE:
        s = sum(f[qkey(lmul(h, g))] for h in GE) / 120
        vals.add(s)
    if len(vals) != 1:
        avg_ok = False
        break
chk("[N3]", "隨機 f（20 個）之 G-平均 f̄(g) = (1/120)Σ_h f(hg) 喺 120 態上恆為同一值",
    avg_ok, "all 20 constant = %s" % avg_ok)

# ---------------------------------------------------------------- N4 degree-2 invariants dim
e1 = (ONE, ZERO, ZERO)
e2 = (ZERO, ONE, ZERO)
e3 = (ZERO, ZERO, ONE)
BAS = (e1, e2, e3)

def Rmat(g):
    cols = [rotate(g, e) for e in BAS]
    return cols                                # cols[j] = R e_j（3-vector of Q5）

def trR(g):
    cols = Rmat(g)
    return cols[0][0] + cols[1][1] + cols[2][2]

chi = {}
for g in GE:
    chi[qkey(g)] = Q5(3) * trR(g)              # M₃ ≅ 3 個 V₃ ⟹ χ = 3·tr ρ

tot = Q5(0)
for g in GE:
    g2 = qmul(g, g)
    cg = chi[qkey(g)]
    cg2 = chi[qkey(g2)]
    tot = tot + (cg * cg + cg2) * Q5(F(1, 2))
dim_sym2 = tot * Q5(F(1, 120))
chk("[N4]", "(Sym² M₃)^G 之維數 = (1/120)Σ_g (χ(g)² + χ(g²))/2 = 6（精確 ℚ(√5)）",
    dim_sym2.b == 0 and dim_sym2.a == 6, "dim = %s" % dim_sym2)

# ---------------------------------------------------------------- N5 six invariants constant
vals = {}
for i in range(3):
    for j in range(i, 3):
        vals[(i, j)] = set()
for g in GE:
    cols = Rmat(g)
    for i in range(3):
        for j in range(i, 3):
            vals[(i, j)].add(dot(cols[i], cols[j]).key())
all_const = all(len(v) == 1 for v in vals.values())
delta = all(vals[(i, j)] == {((F(1) if i == j else F(0)), F(0))} for (i, j) in vals)
chk("[N5]", "6 個二次不變式 ⟨c_i,c_j⟩ 喺 120 態上逐個取同一值（= δ_ij）⟹ 全部常數",
    all_const and delta, "constant = %s ; = δ_ij = %s" % (all_const, delta))

# ---------------------------------------------------------------- N6 H5 recheck
S = [Q5(0)] * 3
Msum = [[Q5(0)] * 3 for _ in range(3)]
for g in GE:
    cols = Rmat(g)
    for i in range(3):
        for j in range(3):
            Msum[i][j] = Msum[i][j] + cols[j][i]
allzero = all(c.is_zero() for row in Msum for c in row)
chk("[N6]", "H5 重核：Σ_{q∈2I} R(q) = 0（3×3，精確）⟹ 唯一 G-不變線性 ctx = 標量",
    allzero, "ΣR = 0 = %s" % allzero)

# ---------------------------------------------------------------- N7 62-axis orbits
oriented = {}
line = {}
for g in GE:
    v = (g[1], g[2], g[3])
    if all(c.is_zero() for c in v):
        continue
    lk = axis_of(g)
    # 定向：首非零分量正
    for c in v:
        if not c.is_zero():
            sg = c.sign()
            break
    okey = (lk, sg)
    oriented.setdefault(okey, g)
    line.setdefault(lk, g)
chk("[N8a]", "定向軸集 = 62（12+20+30；O222 L-SET 重建）",
    len(oriented) == 62, "oriented axes = %d" % len(oriented))

# orbits on oriented axes under 左乘（機器之作用）
seen = set()
orbits = []
for okey, grepr in oriented.items():
    if okey in seen:
        continue
    comp = set()
    for h in GE:
        hg = qmul(h, grepr)
        v = (hg[1], hg[2], hg[3])
        if all(c.is_zero() for c in v):          # identity 無軸 ⟹ 略（首跑漏此行 → sg 殘值 bug）
            continue
        lk = axis_of(hg)
        for c in v:
            if not c.is_zero():
                sg = c.sign()
                break
        comp.add((lk, sg))
    seen |= comp
    orbits.append(len(comp))
orbits.sort()
chk("[N8b]", "左乘喺 62 定向軸上 orbit = 1（大小 62）⟹ 軸層不變函數亦恆等（原擬 12/20/30 係共軛 orbit）",
    orbits == [62], "orbits = %s" % orbits)

# 共軛 orbit（V/F/E 三分）—— 說明 12/20/30 係【共軛】不變量，唔係左乘不變量
def conj_orbits():
    seen2 = set()
    out = []
    for okey, grepr in oriented.items():
        if okey in seen2:
            continue
        comp = set()
        for h in GE:
            hg = qmul(qmul(h, grepr), qconj(h))
            v = (hg[1], hg[2], hg[3])
            if all(c.is_zero() for c in v):
                continue
            lk = axis_of(hg)
            for c in v:
                if not c.is_zero():
                    sg = c.sign()
                    break
            comp.add((lk, sg))
        seen2 |= comp
        out.append(len(comp))
    out.sort()
    return out


corb = conj_orbits()
chk("[N8c]", "共軛 orbit = 3（12 / 20 / 30 = V/F/E）⟹ 三分係【共軛】不變量（非左乘）",
    corb == [12, 20, 30], "conj orbits = %s" % corb)

# ---------------------------------------------------------------- N8 claim
RESULTS.append({"tag": "[N9]", "name": "ledger 層次序敏感：Δ_order = 160/120 > 0（docs/07 §4；唯讀引用）",
                "ok": None, "detail": "claim：唯一次序源 = 讀取序列"})
print("[CLAIM] [N9]  ledger 層 Δ_order = 160/120 > 0（docs/07 §4，唯讀引用）—— 判別力存在 ≠ 生成元存在")

TOT = sum(1 for r in RESULTS if r["ok"] is True)
FAI = sum(1 for r in RESULTS if r["ok"] is False)
CLM = sum(1 for r in RESULTS if r["ok"] is None)
print("\n" + "=" * 132)
print("結論 T-M54‴：狀態層傳遞性 ⟹ 所有 G-不變讀數（任意次數）皆常數 ⟹ H5「零判別力」由 1 次升到全部")
print("   · 2 次不變式 dim = 6，逐個喺 120 態上 = δ_ij（常數）")
print("   · 62 定向軸層：左乘 orbit = 1（傳遞）⟹ 不變函數同樣恆等；12/20/30 係【共軛】orbit，非左乘不變量")
print("   · 判詞負面結果不變：不變讀數唔可能做 forcer（唔係生成元）")
print("=" * 132)
print("RESULT: %d/%d PASS  (%d FAIL, %d claims excluded)" % (TOT, TOT + FAI, FAI, CLM))
print("=" * 132)

with open(os.path.join(DATA, "09_n4_degree_completion.json"), "w", encoding="utf-8") as fh:
    json.dump({"pass": TOT, "fail": FAI, "claims": CLM, "checks": RESULTS,
               "dim_fixed_perm": 120 - rk_mod, "dim_sym2_invariants": str(dim_sym2),
               "axis_orbits": orbits, "oriented_axes": len(oriented)},
              fh, ensure_ascii=False, indent=1)
print("saved: data/09_n4_degree_completion.json")
sys.exit(0 if FAI == 0 else 1)
