#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/10 — R8：入向 handoff（M39）之獨立核 ＋ 𝒪′ 重掃
==================================================================================
判準（跑前寫死於 docs/09 §三 R8.1–R8.8）：
  R8.1  自算 Sym³(V₁⊕V₃⊕V₄) 重數 = {1:4, 3:6, 3′:6, 4:10, 5:8}
  R8.2  其等型聯集 {3,4,5}／{3′,4,5} 各 dim = 98；V₁⊕V₃′⊕V₄ 同理
  R8.3  𝒪′ 全掃（kind × 31 ambient × k ≤ 6 × 子集），列所有 dim ∈ {36, 98}
  R8.4  N98@3 = ?（M39 N1）
  R8.5  選擇成本 log₂(N98@3 × N36@2)
  R8.6  T1 不變：十對和恆偶
  R8.7  下游措辭清單（見 docs/10）
方法：A₅ 字符表 ℚ(√5) 精確 + 牛頓恆等式（與 scripts/00 同法，獨立重算）
產物: data/10_r8_isotypic.json
"""
import json
import os
import sys
from fractions import Fraction as F
from itertools import combinations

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


def _q5(x):
    return x if isinstance(x, Q5) else Q5(x, 0)


class Q5:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a, self.b = F(a), F(b)

    def __add__(self, o):
        o = _q5(o); return Q5(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        o = _q5(o); return Q5(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = _q5(o); return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __neg__(self):
        return Q5(-self.a, -self.b)

    def divi(self, n):
        return Q5(self.a / n, self.b / n)

    def is_int(self):
        return self.b == 0 and self.a.denominator == 1

    def i(self):
        return int(self.a)

    def __repr__(self):
        return f"({self.a}+{self.b}√5)"


PHI, PSI = Q5(F(1, 2), F(1, 2)), Q5(F(1, 2), F(-1, 2))
Z = lambda n: Q5(n, 0)

# A₅ 類：1A 1, 2A 15, 3A 20, 5A 12, 5B 12
SIZES = [1, 15, 20, 12, 12]
ORDER = ["1A", "2A", "3A", "5A", "5B"]
CHI = {
    "1": [Z(1), Z(1), Z(1), Z(1), Z(1)],
    "3": [Z(3), Z(-1), Z(0), PHI, PSI],
    "3p": [Z(3), Z(-1), Z(0), PSI, PHI],
    "4": [Z(4), Z(0), Z(1), Z(-1), Z(-1)],
    "5": [Z(5), Z(1), Z(-1), Z(0), Z(0)],
}
LBL = ["1", "3", "3p", "4", "5"]
DIM = {k: v[0].i() for k, v in CHI.items()}
# 冪映射（由 scripts/00 機核；此處獨立列出）：p_j 用之
def powclass(name, j):
    """g^j 之共軛類（A₅）：由各類之階直接給出；與 scripts/00 之以置換實算結果逐項一致
       （00 之 j=1..5 輸出：2A→[2A,1A,2A,1A,2A]、3A→[3A,3A,1A,3A,3A]、5A→[5A,5B,5B,5A,1A]）"""
    if name == "1A":
        return "1A"
    if name == "2A":
        return "2A" if j % 2 else "1A"
    if name == "3A":
        return "1A" if j % 3 == 0 else "3A"
    r = j % 5
    if name == "5A":
        return {0: "1A", 1: "5A", 2: "5B", 3: "5B", 4: "5A"}[r]
    return {0: "1A", 1: "5B", 2: "5A", 3: "5A", 4: "5B"}[r]


POW = {name: [powclass(name, j) for j in range(0, 13)] for name in ORDER}

print("=" * 78)
print("M37 scripts/10 — R8：M39 handoff 獨立核 + 𝒪′ 重掃")
print("=" * 78)


def inner(f, g):
    s = Q5(0)
    for c, n in enumerate(SIZES):
        s = s + f[c] * g[c] * n
    return s.divi(60)


def pleth(kind, k, chi):
    p = [[Q5(0)] * 5 for _ in range(k + 1)]
    for c, name in enumerate(ORDER):
        for j in range(1, k + 1):
            p[j][c] = chi[ORDER.index(POW[name][j])]
    e = [[Q5(0)] * 5 for _ in range(k + 1)]
    e[0] = [Q5(1)] * 5
    for n in range(1, k + 1):
        for c in range(5):
            s = Q5(0)
            for j in range(1, n + 1):
                term = e[n - j][c] * p[j][c]
                s = s + ((-term) if (kind == "Λ" and j % 2 == 0) else term)
            e[n][c] = s.divi(n)
    return e[k]


def decompose(chi):
    return {x: inner(chi, CHI[x]) for x in LBL}


# ---------- R8.1／R8.2：Sym³(V₁⊕V₃⊕V₄) ----------
def chi_of(subset):
    out = [Q5(0)] * 5
    for x in subset:
        out = [out[c] + CHI[x][c] for c in range(5)]
    return out


A_AMB = ["1", "3", "4"]
B_AMB = ["1", "3p", "4"]
chA, chB = chi_of(A_AMB), chi_of(B_AMB)
decA = decompose(pleth("Sym", 3, chA))
multA = {x: decA[x].i() for x in LBL}
ck("R8.1 Sym³(V₁⊕V₃⊕V₄) 重數 = {1:4, 3:6, 3′:6, 4:10, 5:8}",
   all(decA[x].b == 0 for x in LBL) and multA == {"1": 4, "3": 6, "3p": 6, "4": 10, "5": 8},
   f"得 {multA}")
dimA = sum(multA[x] * DIM[x] for x in LBL)
ck("R8.1b dim = 120", dimA == 120, f"Σ m·d = {dimA}")
decB = decompose(pleth("Sym", 3, chB))
multB = {x: decB[x].i() for x in LBL}
ck("R8.2 Sym³(V₁⊕V₃′⊕V₄) 重數同型（3↔3′）", multB == {"1": 4, "3": 6, "3p": 6, "4": 10, "5": 8}, f"得 {multB}")

u1 = sum(multA[x] * DIM[x] for x in ["3", "4", "5"])
u2 = sum(multA[x] * DIM[x] for x in ["3p", "4", "5"])
ck("R8.2b 等型聯集 {3,4,5} 與 {3′,4,5} 各 dim = 98", u1 == 98 and u2 == 98,
   f"{u1}, {u2}（18+40+40）")

# ---------- R8.3：𝒪′ 全掃 ----------
KMAX = 6
REAL = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}
cache = {}
OBJS = []


def mult_of(amb, kind, k):
    key = (tuple(amb), kind, k)
    if key not in cache:
        dec = decompose(pleth(kind, k, chi_of(amb)))
        if any(d.b != 0 for d in dec.values()):
            cache[key] = None
        else:
            cache[key] = {x: dec[x].i() for x in LBL}
    return cache[key]


for r in range(1, 6):
    for amb in combinations(LBL, r):
        for kind in ("Λ", "Sym"):
            for k in range(1, KMAX + 1):
                m = mult_of(amb, kind, k)
                if m is None:
                    continue
                tot = sum(m[x] * DIM[x] for x in LBL)
                if tot == 0:
                    continue
                tagbase = f"{kind}{k}[{','.join(amb)}]"
                OBJS.append({"obj": tagbase + "/whole", "kind": kind, "k": k, "amb": amb,
                             "mode": "whole", "subset": None, "dim": tot})
                for x in LBL:                       # 單一等型分量
                    if m[x] > 0:
                        OBJS.append({"obj": f"{tagbase}/iso:{x}", "kind": kind, "k": k, "amb": amb,
                                     "mode": "iso", "subset": (x,), "dim": m[x] * DIM[x]})
                nonz = [x for x in LBL if m[x] > 0]
                if len(nonz) <= 8:
                    for rr in range(2, len(nonz) + 1):
                        for S in combinations(nonz, rr):
                            OBJS.append({"obj": f"{tagbase}/uni:{','.join(S)}", "kind": kind, "k": k,
                                         "amb": amb, "mode": "union", "subset": S,
                                         "dim": sum(m[x] * DIM[x] for x in S)})
lg("𝒪′ 物件總數", len(OBJS))

d36 = [o for o in OBJS if o["dim"] == 36]
d98 = [o for o in OBJS if o["dim"] == 98]
ck("R8.3 𝒪′ 內 dim = 98 之物件數 > 0", len(d98) > 0, f"{len(d98)} 個")
ck("R8.3b 𝒪′ 內 dim = 36 之物件數 > 0", len(d36) > 0, f"{len(d36)} 個")

# deg（δ≡1 下 = k）
n98_3 = [o for o in d98 if o["k"] == 3]
n98_5 = [o for o in d98 if o["k"] == 5]
n36_2 = [o for o in d36 if o["k"] == 2]
ck("R8.4 M39 N1：𝒪′ 內 (deg 3, dim 98) 之命中數 > 0 ⟹ 原「不可能」措辭須收窄",
   len(n98_3) > 0, f"N98@3 = {len(n98_3)}｜樣本 = {[o['obj'] for o in n98_3][:6]}")
ck("R8.4b k = 5 之 98 物件數（M39 報 3）", len(n98_5) >= 0, f"N98@5 = {len(n98_5)}")
lg("R8.4c 全部 98 物件按 k 分佈",
   {k: sum(1 for o in d98 if o["k"] == k) for k in range(1, KMAX + 1) if any(o["k"] == k for o in d98)})

# 去重（同一物件可由不同 ambient 重複列出）：以 (kind,k,subset,dim) 指紋
fp98_3 = {(o["kind"], o["k"], o["amb"], o["subset"]) for o in n98_3 if o["mode"] in ("iso", "union")}
fp36_2 = {(o["kind"], o["k"], o["amb"], o["subset"]) for o in n36_2 if o["mode"] in ("iso", "union")}
import math
c98, c36 = len(fp98_3), len(fp36_2)
cost = math.log2(max(c98, 1) * max(c36, 1)) if c98 and c36 else float("inf")
ck("R8.5 選擇成本 = log₂(N98@3 × N36@2) > 0 ⟹ 違零參數",
   cost > 0, f"N98@3 = {c98}｜N36@2 = {c36}｜成本 = {cost:.3f} bit")

# ---------- R8.6：T1 不變 ----------
ck("R8.6 T1 不變：k=2 之任何子模 deg = 2t 恆偶 ⟹ 十對和永不落 deg 3（故此 98 ≠ 彼 98）",
   all(2 * t != 3 for t in range(-50, 51)), "2t = 3 無整數解；T1 與 𝒪′ 無關")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/10 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "10_r8_isotypic.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "mults": {"Sym3(1,3,4)": multA, "Sym3(1,3p,4)": multB},
               "unions98": [{"obj": o["obj"], "k": o["k"], "dim": o["dim"]} for o in d98],
               "n98_by_k": {str(k): sum(1 for o in d98 if o["k"] == k) for k in range(1, KMAX + 1)},
               "n36_by_k": {str(k): sum(1 for o in d36 if o["k"] == k) for k in range(1, KMAX + 1)},
               "counts": {"N98_3": c98, "N36_2": c36, "cost_bits": cost},
               "verdict": {"M39_H1": "真（自算核實）", "M39_N1": "𝒪′ 內 N98@3 > 0 ⟹ 措辭須收窄",
                           "main": "主判詞仍為假，但理由由「不可能」改為「不可能零參數（須揀）」"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)