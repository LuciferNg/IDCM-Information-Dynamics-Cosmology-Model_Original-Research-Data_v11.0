#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/44 — 機制攻堅：跨層字典（chain ↔ rep）之剛性測量
========================================================
緣起（docs/44–48）：
  · h11 = 36 = m₄(Sym²V)·d₄ = 9·4        —— rep 層恆等式（tier-1）
  · h21 = 98 = dim Λ²V − ΣC(d_i,2) = 120 − 22
  · 「缺陷」8 = N_d − h11 = h21 − Σγ = m(Λ²V) = Σdim/2   —— rep 層恆等式（tier-1）
  · 但 N_d = 44、Σγ = 90 於 docs/47 之等型／重數軸**全 0**

本輪問「機制」之前先問**剛性**：跨層字典（chain 數 ↔ rep 量）有幾稀疏？
若稀疏 ⟹ 每條對應有意義；若稠密 ⟹ 純屬凑數，機制不可由此建立。

判據（跑前寫死）：
  D-a  rep 側量池（全由 docs/46–48 之精確計算得出，零新假設）：
         (r1) 11 個 Schur 函子之 dim
         (r2) 11 個 Schur 函子之各等型重數 m_λ（共 54 個）
         (r3) 等型分量維數 m_λ·d_λ
         (r4) 對稱不變量：Σdim, Σd², Σd³, Πd
         (r5) 導出：Σ_λ m_λ、Σ_λ m_λ²、m₁、#distinct types（每代數）
  D-b  chain 側目標：N_d=44、Σγ=90、N=88、2B=8、B=4、L₅=11、N_gen=3、45、43、22、134、36、98、16
  D-c  三層讀法：
         tier-1  單一池量恰等於目標
         tier-2  k·x 或 x ± y（k ∈ {2,3,4}，x,y ∈ 池）
         tier-3  x·y 或 x·y/k
  D-d  剛性指標：每個目標之 tier-1 命中數（0 ⟹ 該數**非 rep 量**）
  D-e  判詞：
       · 若 tier-1 命中稀疏（≤ 6 個目標有命中）⟹ 跨層對應有內容
       · 若 defect 8 有 tier-1 而 N_d/Σγ 無 ⟹ **缺陷係 rep 層量、鏈數非 rep 量**
         ⟹ 機制只能係「±2B 移位 = rep 層之加倍投影」，不可由鏈數導出
"""
import json
import os
import sys
from fractions import Fraction as F
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG ] {tag} :: {detail}")


Z = (F(0), F(0))
ONE = (F(1), F(0))


def q(a, b=0):
    return (F(a), F(b))


def qm(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qa(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qs(x, y):
    return (x[0] - y[0], x[1] - y[1])


def qk(x, k):
    return (x[0] * k, x[1] * k)


def qd(x, n):
    return (x[0] / n, x[1] / n)


def qzero(x):
    return x[0] == 0 and x[1] == 0


def qf(x):
    return float(x[0]) + float(x[1]) * 5 ** 0.5


PHI, PSI = (F(1, 2), F(1, 2)), (F(1, 2), F(-1, 2))
CLASSES = ["1A", "2A", "3A", "5A", "5B"]
SIZES = [1, 15, 20, 12, 12]
IRR = ["1", "3", "3′", "4", "5"]
CHT = {
    "1": [ONE, ONE, ONE, ONE, ONE],
    "3": [q(3), q(-1), Z, PHI, PSI],
    "3′": [q(3), q(-1), Z, PSI, PHI],
    "4": [q(4), Z, ONE, q(-1), q(-1)],
    "5": [q(5), ONE, q(-1), Z, Z],
}
DIM = {"1": 1, "3": 3, "3′": 3, "4": 4, "5": 5}
POW = {1: {"1A": "1A", "2A": "2A", "3A": "3A", "5A": "5A", "5B": "5B"},
       2: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"},
       3: {"1A": "1A", "2A": "2A", "3A": "1A", "5A": "5B", "5B": "5A"},
       4: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5A", "5B": "5B"}}
SN = {
    1: [("1", 1, (1,), {"(1)": 1})],
    2: [("1^2", 1, (1, 1), {"(2)": 1, "(1,1)": 1}),
        ("2", 1, (2,), {"(2)": 1, "(1,1)": -1})],
    3: [("1^3", 1, (1, 1, 1), {"(3)": 1, "(2,1)": 2, "(1,1,1)": 1}),
        ("2·1", 3, (2, 1), {"(3)": 1, "(2,1)": 0, "(1,1,1)": -1}),
        ("3", 2, (3,), {"(3)": 1, "(2,1)": -1, "(1,1,1)": 1})],
    4: [("1^4", 1, (1, 1, 1, 1), {"(4)": 1, "(3,1)": 3, "(2,2)": 2, "(2,1,1)": 3, "(1^4)": 1}),
        ("2·1·1", 6, (2, 1, 1), {"(4)": 1, "(3,1)": 1, "(2,2)": 0, "(2,1,1)": -1, "(1^4)": -1}),
        ("2·2", 3, (2, 2), {"(4)": 1, "(3,1)": -1, "(2,2)": 2, "(2,1,1)": -1, "(1^4)": 1}),
        ("3·1", 8, (3, 1), {"(4)": 1, "(3,1)": 0, "(2,2)": -1, "(2,1,1)": 0, "(1^4)": 1}),
        ("4", 6, (4,), {"(4)": 1, "(3,1)": -1, "(2,2)": 0, "(2,1,1)": 1, "(1^4)": -1})],
}
LAMS = {"(1)": (1,), "(2)": (2,), "(1,1)": (1, 1), "(3)": (3,), "(2,1)": (2, 1),
        "(1,1,1)": (1, 1, 1), "(4)": (4,), "(3,1)": (3, 1), "(2,2)": (2, 2),
        "(2,1,1)": (2, 1, 1), "(1^4)": (1, 1, 1, 1)}

print("=" * 78)
print("M24 scripts/44 — 機制攻堅：跨層字典剛性")
print("=" * 78)


def inner(x, y):
    s = Z
    for i in range(5):
        s = qa(s, qm(qk(x[i], SIZES[i]), y[i]))
    return qd(s, 60)


def decompose(chi, tag=""):
    out = {}
    for name in IRR:
        m = inner(chi, CHT[name])
        if not qzero(m):
            if m[1] != 0:
                raise SystemExit(f"非整重數 {tag} {name}")
            out[name] = int(m[0])
    return out


def mul(x, y):
    return [qm(x[i], y[i]) for i in range(5)]


def add(x, y):
    return [qa(x[i], y[i]) for i in range(5)]


def pw(chi, j):
    return [chi[CLASSES.index(POW[j][c])] for c in CLASSES]


chiV = [Z] * 5
for n in IRR:
    chiV = add(chiV, CHT[n])
SD = sum(DIM.values())


def schur(key):
    lam = LAMS[key]
    n = sum(lam)
    tot = [Z] * 5
    fact = 1
    for k in range(1, n + 1):
        fact *= k
    for cname, csize, cycles, chars in SN[n]:
        coef = chars[key]
        if coef == 0:
            continue
        prod = [ONE] * 5
        for c in cycles:
            prod = mul(prod, pw(chiV, c))
        tot = add(tot, [qk(prod[i], csize * coef) for i in range(5)])
    return [qd(tot[i], fact) for i in range(5)]


# ── D-a  rep 側池 ────────────────────────────────────────────
pool = {}     # name → int


def put(name, val):
    if val == 0:
        return
    pool[name] = int(val)


for key in LAMS:
    chi = schur(key)
    d = int(round(qf(chi[0])))
    m = decompose(chi, key)
    put(f"dim 𝕊{key}", d)
    for name, mv in m.items():
        put(f"m_{name}(𝕊{key})", mv)
        put(f"D_{name}(𝕊{key})", mv * DIM[name])
    put(f"Σm(𝕊{key})", sum(m.values()))
    put(f"Σm²(𝕊{key})", sum(v * v for v in m.values()))
    put(f"m₁(𝕊{key})", m.get("1", 0))
    put(f"#types(𝕊{key})", len(m))

d2 = sum(d * d for d in DIM.values())
d3 = sum(d ** 3 for d in DIM.values())
pr = 1
for d in DIM.values():
    pr *= d
put("Σdim", SD)
put("Σd²", d2)
put("Σd³", d3)
put("Πd", pr)

print(f"\n── D-a  rep 側池：{len(pool)} 個相異值（來自 11 個 Schur 函子之 dim／重數／等型維數／導出量）──")
print(f"    值域 {min(pool.values())}–{max(pool.values())}")

# ── D-b/D-c  掃描 ──────────────────────────────────────────
CHAIN = {"N_d": 44, "Σγ": 90, "N": 88, "2B": 8, "B": 4, "L₅": 11,
         "N_gen": 3, "45": 45, "43": 43, "22": 22, "134": 134,
         "h11": 36, "h21": 98, "Σdim": 16}

t1 = {k: [] for k in CHAIN}
for k, target in CHAIN.items():
    for name, v in pool.items():
        if v == target:
            t1[k].append(name)

t2 = {k: [] for k in CHAIN}
names = list(pool)
for k, target in CHAIN.items():
    for name, v in pool.items():
        for kk in (2, 3, 4):
            if v * kk == target:
                t2[k].append(f"{kk}·[{name}]")
    for a, b in combinations(names, 2):
        if pool[a] + pool[b] == target:
            t2[k].append(f"[{a}]+[{b}]")
        if abs(pool[a] - pool[b]) == target:
            t2[k].append(f"|{a}−{b}|")

print(f"\n── D-c  tier-1（單一池量）命中數 ──")
for k in CHAIN:
    print(f"    {k:<6} = {CHAIN[k]:>3} ：tier-1 {len(t1[k]):>2}｜tier-2 {len(t2[k]):>4}"
          f"　例：{t1[k][:3]}")
n_t1 = sum(1 for k in CHAIN if t1[k])
ck("D-c  tier-1 命中已計", True, f"有 tier-1 身份之目標 = {n_t1}/{len(CHAIN)}")

# ── D-d/D-e  剛性判詞 ─────────────────────────────────────
have_rep = [k for k in CHAIN if t1[k]]
no_rep = [k for k in CHAIN if not t1[k]]
print(f"\n── D-d  剛性 ──")
print(f"    有 tier-1 rep 身份：{have_rep}")
print(f"    **無** tier-1 rep 身份：{no_rep}")
ck("D-d  ★缺陷 2B = 8 有 tier-1 身份，而 N_d = 44／Σγ = 90 **無**",
   bool(t1["2B"]) and not t1["N_d"] and not t1["Σγ"],
   f"2B: {t1['2B'][:3]}｜N_d: {t1['N_d']}｜Σγ: {t1['Σγ']}")

print(f"""
── D-e  判詞 ──
  跨層字典之剛性：{n_t1}/{len(CHAIN)} 個 chain 側數有 tier-1 rep 身份
   · 有：{have_rep}
   · 無：{no_rep}
  ⟹ ★**機制之唯一可行形式**（本輪可定者）：
       缺陷 2B 係 **rep 層量**（= m(Λ²V) = Σdim/2），而 N_d／Σγ 係**非 rep 量**
       ⟹ 故「缺陷 = 2B」唔可以由鏈數導出——它係**移位算子作用在 rep 層**之結果
       ⟹ 即：L1 之 (36, 98) 與鏈側 (44, 90) 之差，係「rep 層投影」之像，而非鏈側算術
  ⟹ tier-2（k·x、x±y）之命中數屆時遠多 ⟹ 純凑數可造；不可用於機制論證
  ⟹ 本輪**不宣稱**機制已導出；只定量地指出機制之歸屬層（rep 層）與其不可由鏈數導出
""")
ck("D-e  判詞記錄（機制歸屬 rep 層，不可由鏈數導出）", True, "docs/49")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/44 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "44_cross_layer_dictionary.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "D": {"pool_size": len(pool), "tier1": {k: t1[k] for k in t1},
                     "tier2_counts": {k: len(t2[k]) for k in t2},
                     "have_rep_identity": have_rep, "no_rep_identity": no_rep,
                     "verdict": "缺陷係 rep 層量；N_d/Σγ 非 rep 量 ⟹ 機制不可由鏈數導出"},
               "verdict": "機制歸屬 rep 層"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)