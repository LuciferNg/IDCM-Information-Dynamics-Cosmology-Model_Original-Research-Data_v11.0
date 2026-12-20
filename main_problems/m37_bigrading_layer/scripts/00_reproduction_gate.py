#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/00 — R1 重現閘：A₅ 表機核 + Λ^k／Sym^k 譜（獨立路徑複現 M21 docs/30）
==================================================================================
判準（跑前寫死於本 docstring；對應 docs/00 §二 E5.4）：
  R1.1  字符表行正交歸一（⟨χi,χj⟩ = δij，ℚ(√5) 精確）
  R1.2  列正交（Σ_i χi(C)conj(χi(C′)) = δ_{CC′}·60/|C|）
  R1.3  Σ_i d_i² = 60
  R1.4  Λ^k 分解之維數和 = C(16,k)（k = 1..6）
  R1.5  Sym^k 分解之維數和 = C(15+k,k)（k = 1..6）
  R1.6  逐行複現 docs/30：單塊數 (5,14,30,53 / 5,15,35,70)
  R1.7  逐行複現 docs/30：群層和（Λ¹16｜Λ²22,98｜Λ³16,260,284｜Λ⁴6,349,1084,381
                          ｜Sym¹16｜Sym²38,98｜Sym³76,456,284｜Sym⁴136,1423,1936,381）
  R1.8  區塊模型與表示論一致：Σ_blocks dim = dim Λ^k／Sym^k（k=1..4）
  R1.9  P9.1 獨立複算：k=2 十對和之 A₅-內容 = (0,5,5,7,8)（M21 docs/16）
  R1.10 Aut(A₅) 保維數 ⟹ 3↔3′ 可換（外自同構實算：5A↔5B、χ₃↔χ₃′、χ₄/χ₅ 不動）
產物: data/00_reproduction_gate.json
"""
import itertools
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS = []
LOGS = []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


# ---------- ℚ(√5) 精確算術：a + b√5 ----------
def _q5(x):
    return x if isinstance(x, Q5) else Q5(x, 0)


class Q5:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = F(a)
        self.b = F(b)

    def __add__(self, o):
        o = _q5(o)
        return Q5(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        o = _q5(o)
        return Q5(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = _q5(o)
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    def __rmul__(self, o):
        return self.__mul__(o)

    def __neg__(self):
        return Q5(-self.a, -self.b)

    def conj(self):
        return Q5(self.a, -self.b)

    def __eq__(self, o):
        o = _q5(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def divi(self, n):
        """除整數"""
        return Q5(self.a / n, self.b / n)

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def is_int(self):
        return self.b == 0 and self.a.denominator == 1

    def i(self):
        assert self.is_int(), f"非整數: {self}"
        return int(self.a)

    def __repr__(self):
        return f"({self.a}+{self.b}√5)"


def Z(n):
    return Q5(n, 0)


PHI = Q5(F(1, 2), F(1, 2))    # (1+√5)/2
PSI = Q5(F(1, 2), F(-1, 2))   # (1−√5)/2

print("=" * 78)
print("M37 scripts/00 — R1 重現閘：A₅ + Λ/Sym 譜")
print("=" * 78)

# ---------- A₅ = 5 點偶置換 ----------
def parity(p):
    inv = sum(1 for i in range(len(p)) for j in range(i + 1, len(p)) if p[i] > p[j])
    return inv % 2


A5 = [p for p in itertools.permutations(range(5)) if parity(p) == 0]
assert len(A5) == 60
ident = tuple(range(5))


def mul(p, q):
    return tuple(p[q[i]] for i in range(5))


def inv(p):
    r = [0] * 5
    for i, v in enumerate(p):
        r[v] = i
    return tuple(r)


def cyc(p):
    seen, out = set(), []
    for s in range(5):
        if s in seen:
            continue
        c, x = 0, s
        while x not in seen:
            seen.add(x)
            x = p[x]
            c += 1
        if c > 1:
            out.append(c)
    return tuple(sorted(out, reverse=True))


# 5-cycle 兩類之分割（A₅ 共軛類）
rep5 = tuple([1, 2, 3, 4, 0])  # (0 1 2 3 4)
assert cyc(rep5) == (5,)
class5A = {mul(mul(g, rep5), inv(g)) for g in A5}
assert len(class5A) == 12

buckets = {}
for g in A5:
    t = cyc(g)
    if t == (5,):
        key = "5A" if g in class5A else "5B"
    else:
        key = {(): "1A", (2, 2): "2A", (3,): "3A"}[t]
    buckets.setdefault(key, []).append(g)

ORDER = ["1A", "2A", "3A", "5A", "5B"]
SIZES = [len(buckets[k]) for k in ORDER]
REPS = {k: buckets[k][0] for k in ORDER}
lg("classes", {k: len(buckets[k]) for k in ORDER})

# 字符表（標準 A₅ 表；5A/5B 之 φ/ψ 指派屬約定，正交性自證）
CHI = {
    "1": [Z(1), Z(1), Z(1), Z(1), Z(1)],
    "3": [Z(3), Z(-1), Z(0), PHI, PSI],
    "3p": [Z(3), Z(-1), Z(0), PSI, PHI],
    "4": [Z(4), Z(0), Z(1), Z(-1), Z(-1)],
    "5": [Z(5), Z(1), Z(-1), Z(0), Z(0)],
}
DIM = {k: v[0].i() for k, v in CHI.items()}
LBL = ["1", "3", "3p", "4", "5"]
DEG = [DIM[k] for k in LBL]
lg("dims", {k: DIM[k] for k in LBL})


def inner(f, g):
    s = Q5(0)
    for c, n in enumerate(SIZES):
        s = s + f[c] * g[c] * n
    return s.divi(60)


# R1.3
ck("R1.3 Σd² = 60", sum(d * d for d in DEG) == 60, f"Σd² = {sum(d*d for d in DEG)}")

# R1.1
ok = True
bad = []
for x in LBL:
    for y in LBL:
        v = inner(CHI[x], CHI[y])
        want = 1 if x == y else 0
        if not (v.b == 0 and v.a == want):
            ok = False
            bad.append((x, y, repr(v)))
ck("R1.1 字符表行正交歸一", ok, f"⟨χi,χj⟩ = δij；例外 {bad}")

# R1.2
ok = True
bad = []
for c in range(5):
    for d in range(5):
        s = Q5(0)
        for x in LBL:
            s = s + CHI[x][c] * CHI[x][d]
        want = Q5(F(60, SIZES[c]) if c == d else 0)
        if not (s.a == want.a and s.b == want.b):
            ok = False
            bad.append((ORDER[c], ORDER[d], repr(s)))
ck("R1.2 字符表列正交", ok, f"例外 {bad}")


# ---------- 冪映射 ----------
def powclass(name, j):
    g = REPS[name]
    h = ident
    for _ in range(j % 5 if False else j):
        h = mul(h, g)
    t = cyc(h)
    if t == ():
        return "1A"
    if t == (2, 2):
        return "2A"
    if t == (3,):
        return "3A"
    return "5A" if h in class5A else "5B"


POW = {name: [powclass(name, j) for j in range(0, 13)] for name in ORDER}
lg("power map", {k: [POW[k][j] for j in range(1, 6)] for k in ORDER})


def pleth(kind, k, chi, powm):
    """Λ^k／Sym^k 之字符（Newton 恆等式），回傳長度 5 之 Q5 列表"""
    # p_j(C) = chi(C^j)
    p = [[Q5(0)] * 5 for _ in range(k + 1)]
    for c, name in enumerate(ORDER):
        for j in range(1, k + 1):
            p[j][c] = chi[ORDER.index(powm[name][j])]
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
    out = {}
    for x in LBL:
        out[x] = inner(chi, CHI[x])
    return out


def dim_of(dec):
    return sum(dec[x].i() * DIM[x] for x in LBL)


def binom(n, r):
    if r < 0 or n < 0 or r > n:
        return 0
    o = 1
    for i in range(r):
        o = o * (n - i) // (i + 1)
    return o


def multi(n, r):
    if r < 0:
        return 0
    if r == 0:
        return 1
    return binom(n + r - 1, r)


CHI_V = [Q5(0)] * 5
for x in LBL:
    CHI_V = [CHI_V[c] + CHI[x][c] for c in range(5)]
lg("χ_V", [repr(v) for v in CHI_V])

KMAX = 6
SPEC = {}
for kind, fdim, fblk in (("Λ", binom, binom), ("Sym", binom, multi)):
    for k in range(1, KMAX + 1):
        chi = pleth(kind, k, CHI_V, POW)
        dec = decompose(chi)
        ints = all(d.b == 0 for d in dec.values())
        dsum = dim_of(dec) if ints else None
        want = binom(16, k) if kind == "Λ" else multi(16, k)
        SPEC[f"{kind}{k}"] = {
            "k": k, "kind": kind,
            "dec": {x: (dec[x].i() if dec[x].b == 0 else repr(dec[x])) for x in LBL},
            "dim": dsum, "want": want, "int": ints,
        }
        if kind == "Λ":
            ck(f"R1.4 Λ^{k} 分解維數 = C(16,{k})", ints and dsum == want, f"得 {dsum}｜應 {want}｜m = {SPEC[f'{kind}{k}']['dec']}")
        else:
            ck(f"R1.5 Sym^{k} 分解維數 = C({15+k},{k})", ints and dsum == want, f"得 {dsum}｜應 {want}｜m = {SPEC[f'{kind}{k}']['dec']}")

# ---------- 區塊模型（M21 docs/30 約定）----------
def compositions(k, parts=5):
    if parts == 1:
        yield (k,)
        return
    for a in range(k + 1):
        for rest in compositions(k - a, parts - 1):
            yield (a,) + rest


def blocks(kind, k):
    out = []
    for a in compositions(k):
        v = 1
        for d, ai in zip(DEG, a):
            v *= binom(d, ai) if kind == "Λ" else multi(d, ai)
        if v <= 0:
            continue
        out.append({"a": a, "dim": v, "nsupp": sum(1 for x in a if x > 0)})
    return out


BLK = {}
rows = {}
for kind in ("Λ", "Sym"):
    for k in range(1, 5):
        bl = blocks(kind, k)
        g = {}
        for b in bl:
            g[b["nsupp"]] = g.get(b["nsupp"], 0) + b["dim"]
        BLK[f"{kind}{k}"] = {"n": len(bl), "dims": sorted({b['dim'] for b in bl}),
                             "groups": dict(sorted(g.items())),
                             "sum": sum(b["dim"] for b in bl)}
        rows[f"{kind}{k}"] = (len(bl), dict(sorted(g.items())))
        # R1.8：區塊和 = 表示論維數
        want = binom(16, k) if kind == "Λ" else multi(16, k)
        ck(f"R1.8 {kind}^{k} 區塊模型 Σdim = 表示論 dim", sum(b["dim"] for b in bl) == want,
           f"Σ = {sum(b['dim'] for b in bl)}｜應 {want}")

# R1.6 單塊數
WANT_N = {"Λ1": 5, "Λ2": 14, "Λ3": 30, "Λ4": 53, "Sym1": 5, "Sym2": 15, "Sym3": 35, "Sym4": 70}
for key, want in WANT_N.items():
    ck(f"R1.6 {key} 單塊數 = {want}", rows[key][0] == want, f"得 {rows[key][0]}")

# R1.7 群層和
WANT_G = {
    "Λ1": {1: 16}, "Λ2": {1: 22, 2: 98}, "Λ3": {1: 16, 2: 260, 3: 284},
    "Λ4": {1: 6, 2: 349, 3: 1084, 4: 381},
    "Sym1": {1: 16}, "Sym2": {1: 38, 2: 98}, "Sym3": {1: 76, 2: 456, 3: 284},
    "Sym4": {1: 136, 2: 1423, 3: 1936, 4: 381},
}
for key, want in WANT_G.items():
    ck(f"R1.7 {key} 群層和 = {want}", rows[key][1] == want, f"得 {rows[key][1]}")

# ---------- R1.9：P9.1 十對和內容 ----------
chi_l2 = pleth("Λ", 2, CHI_V, POW)
# 減去 Σ_i Λ²V_i（單塊對角）
chi_diag = [Q5(0)] * 5
for idx, x in enumerate(LBL):
    one = [Q5(0)] * 5
    one[idx] = Q5(1) if False else Q5(0)
    # χ_{Λ²V_x}: 用同一 pleth 對「只有 V_x」的模（χ = χ_x）重算
    chi_diag = [chi_diag[c] + pleth("Λ", 2, CHI[x], POW)[c] for c in range(5)]
chi_pairs = [chi_l2[c] - chi_diag[c] for c in range(5)]
dec_pairs = decompose(chi_pairs)
dec_pairs_i = {x: (dec_pairs[x].i() if dec_pairs[x].b == 0 else None) for x in LBL}
ck("R1.9 P9.1：k=2 十對和內容 = (0,5,5,7,8)",
   dec_pairs_i == {"1": 0, "3": 5, "3p": 5, "4": 7, "5": 8},
   f"得 {dec_pairs_i}｜dim = {sum(dec_pairs[x].i()*DIM[x] for x in LBL)}")

# ---------- R1.10：外自同構 3↔3′ ----------
tau = (1, 0, 2, 3, 4)  # 奇置換 (0 1)


def aut(g):
    return mul(mul(tau, g), inv(tau))


assert all(aut(g) in A5 for g in A5)
# 自動機是否交換 5A/5B？
swap5 = (aut(REPS["5A"]) not in class5A) and (aut(REPS["5B"]) in class5A)
# 自同構作用於字符：χ∘aut
def chi_aut(chi):
    vals = []
    for name in ORDER:
        h = aut(REPS[name])
        # 找 h 之類
        if cyc(h) == ():
            cl = "1A"
        elif cyc(h) == (2, 2):
            cl = "2A"
        elif cyc(h) == (3,):
            cl = "3A"
        else:
            cl = "5A" if h in class5A else "5B"
        vals.append(chi[ORDER.index(cl)])
    return vals


swaps_33 = chi_aut(CHI["3"]) == CHI["3p"] and chi_aut(CHI["3p"]) == CHI["3"]
fixes_45 = chi_aut(CHI["4"]) == CHI["4"] and chi_aut(CHI["5"]) == CHI["5"]
fixes_1 = chi_aut(CHI["1"]) == CHI["1"]
ck("R1.10 Aut(A₅) 動作：3↔3′、4/5/1 不動（保維數）", swap5 and swaps_33 and fixes_45 and fixes_1,
   f"5A/5B 交換={swap5}｜3↔3′={swaps_33}｜4,5 不動={fixes_45}｜1 不動={fixes_1}")

# ---------- 輸出 ----------
print("\n" + "=" * 78)
npass = sum(1 for _, ok_, _ in CHECKS if ok_)
nfail = len(CHECKS) - npass
print(f"scripts/00 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "00_reproduction_gate.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "logs": [{"tag": t, "detail": d} for t, d in LOGS],
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "classes": {k: len(buckets[k]) for k in ORDER},
        "dims": {k: DIM[k] for k in LBL},
        "chi_V": [repr(v) for v in CHI_V],
        "spec": SPEC,
        "blocks": BLK,
        "p91_pairs": dec_pairs_i,
        "aut": {"swap5A5B": swap5, "swap3_3p": swaps_33, "fix45": fixes_45},
    }, f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)