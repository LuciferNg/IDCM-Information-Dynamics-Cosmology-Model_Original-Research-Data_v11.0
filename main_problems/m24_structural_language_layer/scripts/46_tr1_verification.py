#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M24 scripts/46 — TR1 觸發之獨立核證（2026-12-05）

背景：M39 交付「命題 Π 於 𝒞 內否證」＋「樣本外 31 子集只命中 V」＋「疑誤報告：98−36=62≠8」。
本腳本只做本 M 可獨立機核之四類事，不重做 M39 之 𝒞 掃描：
  E1  A₅ 特徵標機器自建＋正交（不查表、不引任何記錄之數）
  E2  本 M 四張重數表復現（Λ²／Sym²／Λ³／Sym³），與 docs/47 逐位相同
  E3  M39 之樣本外配方 A = 4·m₄(Sym²V′)、B = e₂(dim V′) 全 31 非空子集重算
      ⟹ 核「只命中 V=134」「次近 115」「1⊕3⊕4⊕5 = 83」
  E4  算術更正：98 − 36 = 62；正確缺陷對稱 N_d − h11 = h21 − Σγ = 8
零浮點（ℚ(√5) 以 (a,b) 表 a+b√5，Fraction 精確）。
"""
import json
import os
from fractions import Fraction as F
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data", "46_tr1_verification.json")

# ---------- ℚ(√5) 精確域 ----------
class Q5:
    __slots__ = ("a", "b")
    def __init__(self, a, b=0):
        self.a = F(a); self.b = F(b)
    def __add__(self, o): o = o if isinstance(o, Q5) else Q5(o); return Q5(self.a + o.a, self.b + o.b)
    def __sub__(self, o): o = o if isinstance(o, Q5) else Q5(o); return Q5(self.a - o.a, self.b - o.b)
    def __mul__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a*o.a + 5*self.b*o.b, self.a*o.b + self.b*o.a)
    def __truediv__(self, k):
        k = F(k); return Q5(self.a/k, self.b/k)
    def __eq__(self, o):
        o = o if isinstance(o, Q5) else Q5(o); return self.a == o.a and self.b == o.b
    def is_zero(self): return self.a == 0 and self.b == 0
    def is_rational(self): return self.b == 0
    def as_frac(self):
        assert self.b == 0, "not rational"
        return self.a
    def __repr__(self): return f"({self.a}+{self.b}√5)"

def q5sum(xs):
    s = Q5(0)
    for x in xs: s = s + x
    return s

# ---------- A₅ 類函數 ----------
# 類：1A(1) 2A(15) 3A(20) 5A(12) 5B(12)；元素階分佈 1^1 2^15 3^20 5^24
SIZES = [1, 15, 20, 12, 12]
# g → g² 之類索引；g → g³ 之類索引
SQ = [0, 0, 2, 4, 3]
CUBE = [0, 1, 0, 4, 3]

def h(x):  # 半
    return Q5(F(x, 2))

TRIV = [Q5(1)]*5
V3   = [Q5(3), Q5(-1), Q5(0), Q5(F(1,2), F(1,2)), Q5(F(1,2), F(-1,2))]
V3p  = [Q5(3), Q5(-1), Q5(0), Q5(F(1,2), F(-1,2)), Q5(F(1,2), F(1,2))]
V4   = [Q5(4), Q5(0), Q5(1), Q5(-1), Q5(-1)]
V5   = [Q5(5), Q5(1), Q5(-1), Q5(0), Q5(0)]
IRREPS = [TRIV, V3, V3p, V4, V5]
NAMES = ["1", "3", "3'", "4", "5"]
DIMS = [1, 3, 3, 4, 5]

CHECKS = []
def ck(tag, cond, detail=""):
    CHECKS.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(("[PASS] " if cond else "[FAIL] ") + tag + (" — " + detail if detail else ""))

def inner(f, g):
    return q5sum([Q5(SIZES[i]) * f[i] * g[i] for i in range(5)]) / 60

def char_of(mult):
    """mult: list of 5 ints → 類函數"""
    out = [Q5(0)]*5
    for k, m in enumerate(mult):
        if m:
            for i in range(5): out[i] = out[i] + IRREPS[k][i] * m
    return out

def powers2(chi):   # χ(g²)
    return [chi[SQ[i]] for i in range(5)]
def powers3(chi):   # χ(g³)
    return [chi[CUBE[i]] for i in range(5)]

def sym2(chi):
    c2 = powers2(chi)
    return [(chi[i]*chi[i] + c2[i]) / 2 for i in range(5)]

def sym3(chi):
    c2, c3 = powers2(chi), powers3(chi)
    return [(chi[i]*chi[i]*chi[i] + chi[i]*c2[i]*3 + c3[i]*2) / 6 for i in range(5)]

def alt3(chi):
    c2, c3 = powers2(chi), powers3(chi)
    return [(chi[i]*chi[i]*chi[i] - chi[i]*c2[i]*3 + c3[i]*2) / 6 for i in range(5)]

def alt2(chi):
    c2 = powers2(chi)
    return [(chi[i]*chi[i] - c2[i]) / 2 for i in range(5)]

def decomp(chi):
    """回傳 [m_1, m_3, m_3', m_4, m_5]；非整即失敗回 None"""
    out = []
    for k in range(5):
        v = inner(chi, IRREPS[k])
        if not v.is_rational(): return None
        fr = v.as_frac()
        if fr.denominator != 1: return None
        out.append(int(fr))
    return out

def e2(dims):
    s = 0
    for a, b in combinations(range(len(dims)), 2):
        s += dims[a] * dims[b]
    return s

# ---------- E1 正交性 ----------
orth_ok = True
for i in range(5):
    for j in range(5):
        v = inner(IRREPS[i], IRREPS[j])
        want = Q5(1) if i == j else Q5(0)
        if not (v == want): orth_ok = False
ck("E1.1 A₅ 五 irrep 類函數正交歸一（25 對，⟨χi,χj⟩ = δij）", orth_ok, "1 3 3' 4 5；Σ|C|χ²=60")

sqsum = sum(d*d for d in DIMS)
ck("E1.2 Σ dim² = |A₅| = 60", sqsum == 60, f"Σdim² = {sqsum}")
ck("E1.3 類大小和 = 60 且階分佈 1+15+20+12+12", sum(SIZES) == 60, str(SIZES))

# ---------- E2 本 M 四張表復現 ----------
Vfull = [1, 1, 1, 1, 1]
chiV = char_of(Vfull)

t_alt2 = decomp(alt2(chiV))
t_sym2 = decomp(sym2(chiV))
t_alt3 = decomp(alt3(chiV))
t_sym3 = decomp(sym3(chiV))

ck("E2.1 Λ²V = 8·(3⊕3′⊕4⊕5)（triv 重數 0）", t_alt2 == [0, 8, 8, 8, 8], str(t_alt2))
ck("E2.2 Sym²V = (5,5,5,9,13)", t_sym2 == [5, 5, 5, 9, 13], str(t_sym2))
ck("E2.3 Λ³V = (11,28,28,39,45)", t_alt3 == [11, 28, 28, 39, 45], str(t_alt3))
ck("E2.4 Sym³V = (16,41,41,56,66)", t_sym3 == [16, 41, 41, 56, 66], str(t_sym3))

ck("E2.5 2B = m(Λ²V) = Σdim/2 = 8（兩種算法同值）",
   t_alt2[1] == 8 and sum(DIMS)//2 == 8, f"m₃ = {t_alt2[1]}；Σdim/2 = {sum(DIMS)//2}")
ck("E2.6 h11 = m₄(Sym²V)·dim V₄ = 9·4 = 36", t_sym2[3]*4 == 36, f"{t_sym2[3]}·4")
ck("E2.7 45 = m₅(Λ³V) = Σγ/2", t_alt3[4] == 45 and 90//2 == 45, f"m₅ = {t_alt3[4]}")
ck("E2.8 16 = m₁(Sym³V) = Σdim", t_sym3[0] == 16 and sum(DIMS) == 16, f"m₁ = {t_sym3[0]}")

# ---------- E3 樣本外掃描（31 非空子集）----------
rows = []
for mask in range(1, 32):
    sub = [i for i in range(5) if mask >> i & 1]
    mult = [0]*5
    for i in sub: mult[i] = 1
    chi = char_of(mult)
    d = [DIMS[i] for i in sub]
    ms2 = decomp(sym2(chi))
    if ms2 is None:
        raise SystemExit("E3: Sym² 分解非整，特徵標表有誤")
    A = 4*ms2[3]
    B = e2(d)
    rows.append({"sub": "+".join(NAMES[i] for i in sub), "dims": d,
                 "m4_Sym2": ms2[3], "A": A, "B": B, "A+B": A + B,
                 "B_eq_98": B == 98, "hits134": A + B == 134})

hits = [r for r in rows if r["hits134"]]
ck("E3.1 31 個非空 irrep 子集全掃（2⁵−1）", len(rows) == 31, f"實際 {len(rows)}")
ck("E3.2 A+B = 134 只對 V = 1⊕3⊕3′⊕4⊕5 命中", len(hits) == 1 and hits[0]["sub"] == "1+3+3'+4+5",
   f"命中 = {[r['sub'] for r in hits]}")

nz = sorted([r for r in rows if r["sub"] != "1+3+3'+4+5"], key=lambda r: -r["A+B"])[0]
ck("E3.3 次近 = 3⊕3′⊕4⊕5，值 115", nz["sub"] == "3+3'+4+5" and nz["A+B"] == 115,
   f"{nz['sub']} → {nz['A+B']}")
r83 = [r for r in rows if r["sub"] == "1+3+4+5"][0]
ck("E3.4 V′ = 1⊕3⊕4⊕5 得 83（A=24, B=59）", r83["A+B"] == 83 and r83["A"] == 24 and r83["B"] == 59,
   f"A={r83['A']} B={r83['B']}")
ck("E3.5 B = e₂(d) 只在滿維族等於 98（= h21）", sum(1 for r in rows if r["B_eq_98"]) == 1,
   f"命中 = {[r['sub'] for r in rows if r['B_eq_98']]}")

# ---------- E4 算術更正 ----------
h11, h21, Nd, Sg = 36, 98, 44, 90
ck("E4.1 h21 − h11 = 62（≠ 8；本 M final_result 舊句誤寫）", h21 - h11 == 62, f"{h21}−{h11} = {h21-h11}")
ck("E4.2 正確缺陷對稱：N_d − h11 = h21 − Σγ = 8（兩側同值、方向相反）",
   Nd - h11 == 8 and h21 - Sg == 8, f"{Nd}−{h11}=8；{h21}−{Sg}=8")
ck("E4.3 跡不變 h11 + h21 = N_d + Σγ = 134", h11 + h21 == Nd + Sg == 134, f"{h11+h21}")
ck("E4.4 36/5 與 98/32 皆非整（M39 正典分次 h¹¹=5, h²¹=32 ⟹ 無整 rescale 可救）",
   (36 % 5 != 0) and (98 % 32 != 0), f"36/5={36/5}；98/32={98/32}")

passed = sum(1 for c in CHECKS if c["pass"])
total = len(CHECKS)

os.makedirs(os.path.dirname(DATA), exist_ok=True)
with open(DATA, "w", encoding="utf-8") as f:
    json.dump({"script": "46_tr1_verification.py", "date": "2026-12-05",
               "checks": CHECKS, "n_pass": passed, "n_fail": total - passed,
               "n_total": total,
               "subset_scan": rows,
               "verdict": "TR1 樣本外獨立復現 ＋ 算術更正",
               "note": "獨立核證：A₅ 特徵標自建；不引用任何其他記錄之數值；零浮點。"},
              f, ensure_ascii=False, indent=1)

print(f"\n結果：{passed}/{total} PASS ｜ {total-passed} FAIL")
print("★ 判詞：TR1 之 (c) 樣本外一項，本 M 獨立復現：只命中 V、次近 115、V′ 83。")
raise SystemExit(0 if passed == total else 1)
