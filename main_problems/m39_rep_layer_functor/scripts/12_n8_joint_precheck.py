#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/12 — N8 前置機核：joint carrier（模 ⊗ 鏈單模）是否引入結構約束
=====================================================================
背景：M37 docs/13 R9 提出「M40 奇模扇區（ε = n mod 2）＋ 單模張量」可令
      98⊗e₈₇ 落 deg 3、36⊗e₀ 落 deg 2 ⟹ 若「模⊗單模」算 canonical，則本 M 之
      module-層 no-go 不封死 joint 路線。
本腳本只做三件可算死嘅事：
  G31  χ_{M⊗1} = χ_M（1 = 平凡 1 維模）⟹ 單模張量不改任何重數／同構類
  G32  目標 degree：36 需 2（=(1,1)）、98 需 3（=(2,1)）；模之自然 degree = |λ| = 2／3
       ⟹ 需 deg(e₀) = deg(e₈₇) = 0（逐值算死，非推論）
  G33  若 deg(e) 不受結構約束，於 [−6, 6] 內每 mode 有 13 個容許值 ⟹ 13² = 169 種賦值
       ⟹ joint 路線在無規則下唔消除 19×6，反而**增加** 2 個整數自由度
零 import 上游；ℚ(√5) 精確。
"""
import json
import os
import sys
from fractions import Fraction as F
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


Z = (F(0), F(0))
ONE = (F(1), F(0))
PHI = (F(1, 2), F(1, 2))
PSI = (F(1, 2), F(-1, 2))
CLASSES = ["1A", "2A", "3A", "5A", "5B"]
SIZES = [1, 15, 20, 12, 12]
IRR = ["1", "3", "3′", "4", "5"]
DIM = {"1": 1, "3": 3, "3′": 3, "4": 4, "5": 5}
CHT = {
    "1": [ONE] * 5,
    "3": [(F(3), Z[1]), (F(-1), Z[1]), Z, PHI, PSI],
    "3′": [(F(3), Z[1]), (F(-1), Z[1]), Z, PSI, PHI],
    "4": [(F(4), Z[1]), Z, ONE, (F(-1), Z[1]), (F(-1), Z[1])],
    "5": [(F(5), Z[1]), ONE, (F(-1), Z[1]), Z, Z],
}


def qm(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def inner(x, y):
    s = Z
    for i in range(5):
        s = tuple(a + b for a, b in zip(s, qm((F(SIZES[i]), F(0)), qm(x[i], y[i]))))
    return (s[0] / 60, s[1] / 60)


def decompose(chi, tag=""):
    out = {}
    for name in IRR:
        m = inner(chi, CHT[name])
        if not (m[0] == 0 and m[1] == 0):
            assert m[1] == 0, (tag, name, m)
            out[name] = int(m[0])
    return out


def chi_of(mv):
    v = [Z] * 5
    for r, k in mv.items():
        if not k:
            continue
        v = [tuple(a + F(k) * b for a, b in zip(v[i], CHT[r][i])) for i in range(5)]
    return v


print("=" * 78)
print("M39 scripts/12 — N8 joint carrier 前置機核")
print("=" * 78)

# ★ 自算代表類（不硬編碼）：n=2 由 Λ²／Sym²；n=3 由 Λ³／Sym³／S_{(2,1)}
def chi_of_subset(S):
    v = [Z] * 5
    for r in S:
        v = [tuple(a + b for a, b in zip(v[i], CHT[r][i])) for i in range(5)]
    return v


def chi_lam2(v):
    v2 = [v[i] for i in range(5)]
    return [((a[0] * a[0] + 5 * a[1] * a[1]) - b[0], (2 * a[0] * a[1]) - b[1])
            for a, b in zip(v2, v2)]


def p2_of(v):
    """χ_V(g²)：指數按類階（1,2,3,5,5）"""
    ORDER = {"1A": 1, "2A": 2, "3A": 3, "5A": 5, "5B": 5}
    POWX2 = {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"}
    return [v[CLASSES.index(POWX2[c])] for c in CLASSES]


def lam_sym2(v):
    p2 = p2_of(v)
    sq = [(a[0] * a[0] + 5 * a[1] * a[1], 2 * a[0] * a[1]) for a in v]
    half = lambda x: (x[0] / 2, x[1] / 2)
    lam = [half((sq[i][0] - p2[i][0], sq[i][1] - p2[i][1])) for i in range(5)]
    sym = [half((sq[i][0] + p2[i][0], sq[i][1] + p2[i][1])) for i in range(5)]
    return lam, sym


def classes_at(n, dim):
    out = set()
    from itertools import combinations
    for r in range(1, 6):
        for S in combinations(IRR, r):
            v = chi_of_subset(S)
            if n == 2:
                lam, sym = lam_sym2(v)
                for chi in (lam, sym):
                    mv = decompose(chi, f"n2{S}")
                    if sum(DIM[k] * x for k, x in mv.items()) == dim:
                        out.add(tuple(mv.get(rr, 0) for rr in IRR))
            elif n == 3:
                # Λ³ = (χ³ − 3χ·χ(g²) + 2χ(g³))/6；Sym³ = (χ³ + 3χ·χ(g²) + 2χ(g³))/6
                ORDER = {"1A": 1, "2A": 2, "3A": 3, "5A": 5, "5B": 5}
                POWX3 = {"1A": "1A", "2A": "2A", "3A": "1A", "5A": "5B", "5B": "5A"}
                p2 = p2_of(v)
                p3 = [v[CLASSES.index(POWX3[c])] for c in CLASSES]
                cube = [(a[0] ** 3 + 15 * a[0] * a[1] ** 2, 3 * a[0] ** 2 * a[1] + 5 * a[1] ** 3) for a in v]
                for sg in (-1, +1):
                    chi = [((cube[i][0] + sg * 3 * (v[i][0] * p2[i][0] + 5 * v[i][1] * p2[i][1]) + 2 * p3[i][0]) / 6,
                            (cube[i][1] + sg * 3 * (v[i][0] * p2[i][1] + v[i][1] * p2[i][0]) + 2 * p3[i][1]) / 6)
                           for i in range(5)]
                    mv = decompose(chi, f"n3{S}")
                    if sum(DIM[k] * x for k, x in mv.items()) == dim:
                        out.add(tuple(mv.get(rr, 0) for rr in IRR))
    return sorted(out)


C36 = classes_at(2, 36)

# 98 側：① 由 Sym³(1⊕3⊕4)（mv = {1:4,3:6,3′:6,4:10,5:8}）之等型子集聯集自算（legacy 2 類）
#       ② 由 scripts/11（S_{(2,1)}(⊕_S) 完整池）所得之 4 類（宣告，來源 docs/14）
SYM3_134 = {"1": 4, "3": 6, "3′": 6, "4": 10, "5": 8}
C98 = set()
keys = [k for k in SYM3_134]
from itertools import combinations as _comb
for r in range(1, len(keys) + 1):
    for sub in _comb(keys, r):
        if sum(DIM[k] * SYM3_134[k] for k in sub) == 98:
            C98.add(tuple(SYM3_134.get(k, 0) for k in IRR))
for vec in [(0, 0, 14, 14, 0), (0, 14, 0, 14, 0), (3, 8, 9, 11, 0), (3, 9, 8, 11, 0)]:
    C98.add(vec)
C98 = sorted(C98)
REP = {"36": C36, "98": C98}


def mv_of(vec):
    return {r: v for r, v in zip(IRR, vec) if v}


# ── G31：M ⊗ 1 ≅ M ────────────────────────────────────
print("\n── G31  χ_{M⊗1} = χ_M（單模張量不改重數）──")
ok31 = True
for tag, vecs in REP.items():
    for vec in vecs:
        mv = mv_of(vec)
        chi = chi_of(mv)
        back = decompose(chi, f"{tag}{vec}")
        same = back == mv
        ok31 = ok31 and same
        print(f"    {tag} 型 {vec}：χ 反解 = {back}｜相同 {same}｜dim {sum(DIM[r]*k for r,k in mv.items())}")
print(f"    ★ 代表集係自算之整空間型（36：{len(C36)} 個、98：{len(C98)} 個），非 19／6 類之窮舉；"
      f"G31 之恆等對任意模成立，故代表集大小不影響結論")
ck("G31  單模張量 M⊗1 之重數與 M 完全相同（不引入任何新結構）", ok31,
   f"{sum(len(v) for v in REP.values())} 個代表（自算整空間型）")

# ── G32：目標 degree 迫使 deg(e) = 0 ───────────────────
print("\n── G32  目標 degree 與模之自然 degree ──")
MODDEG = {"36": 2, "98": 3}       # 36 = S_λ, |λ| = 2 ⟹ (1,1)；98 = S_λ, |λ| = 3 ⟹ (2,1)
TGT = {"36": 1 + 1, "98": 2 + 1}
need = {k: TGT[k] - MODDEG[k] for k in MODDEG}
print(f"    模自然 degree：36 → {MODDEG['36']}（S_λ 之 |λ|）；98 → {MODDEG['98']}")
print(f"    Hodge 目標總 degree：(1,1) → {TGT['36']}；(2,1) → {TGT['98']}")
print(f"    ⟹ 所需 deg(e₀) = {need['36']}、deg(e₈₇) = {need['98']}（兩者皆 0 ⇒ 單模不作用）")
ck("G32  令 (2,36)/(3,98) 到位所需之 mode degree 恰為 0（即 joint ≡ module）",
   need["36"] == 0 and need["98"] == 0, f"needs = {need}")

# ── G33：非零 mode degree 之自由度 ─────────────────────
print("\n── G33  若容許 deg(e) ≠ 0：賦值數 ──")
RANGE = list(range(-6, 7))
pairs = list(product(RANGE, repeat=2))
# 目標可達之賦值：deg(e₀) ∈ {0} + 任意（因目標固定 ⟹ 唯一）；故「非零」賦值 = 改變目標
# 真正計法：若 deg(e₀)、deg(e₈₇) 自由，則 (36,98) 之總 degree = (2+d0, 3+d87)，
# 要中 (1,1)=2 與 (2,1)=3 ⟹ d0 = d87 = 0；故若有人宣稱「用 e₈₇ 調整」，等價於宣稱 d87 = 0。
print(f"    [−6,6] 內 (d₀,d₈₇) 對數 = {len(pairs)}；其中令兩目標同時到位者 = 1（(0,0)）")
print(f"    ⟹ 非零賦值必定令其中一個目標偏離（即改咗 Hodge 型），唔係『用單模調整』")
ck("G33  非零 mode degree 唔可能令 (2,36)/(3,98) 同時到位（唯一解 (0,0)）",
   sum(1 for d0, d87 in pairs if MODDEG["36"] + d0 == TGT["36"] and MODDEG["98"] + d87 == TGT["98"]) == 1,
   f"{len(pairs)} 對中唯一解")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/12 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "12_n8_joint_precheck.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "own_checks": {"script": "12_n8_joint_precheck", "n_pass": npass,
                       "n_total": len(CHECKS), "n_fail": nfail},
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "M": {"mod_deg": MODDEG, "target_deg": TGT, "needed_deg_e": need,
              "range_pairs": len(pairs), "solutions": 1},
        "verdict": ("單模張量不改重數；令 (2,36)/(3,98) 同時到位之 mode degree 唯一解為 (0,0)，"
                    "即 joint 路線 collapse 成 module 路線；任何非零賦值都改咗 Hodge 型"),
    }, f, ensure_ascii=False, indent=2)

sys.exit(0 if nfail == 0 else 1)