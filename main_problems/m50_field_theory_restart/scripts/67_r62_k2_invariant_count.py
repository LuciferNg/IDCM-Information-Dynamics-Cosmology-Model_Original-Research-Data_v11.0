#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
67_r62_k2_invariant_count.py — R62／K2：A₅ 不變量計數（全在 M50 記錄內代跑）

目的：不解 M52／M57 之腳本，只在本 O 記錄內獨立計算 AK6 兩支所爭之量：
  ① dim Inv(V₃⊗V₃⊗Sym²V₅)  —— AK6-B 之載體
  ② dim Inv(Sym²V₃⊗Sym²V₅) —— 若 Y 必對稱之載體
  ③ dim Inv(Λ²V₃⊗Sym²V₅)  —— 若存在反稱不變 texture ⟹ Y 不必對稱
  ④ 各軸類（C₃／C₅／D₃／D₅）之固定子空間維數（秩之上界）

判準凍結：
 C1 χ₅ 由 R59 交付之 5-irrep 矩陣逐元素實算，必須等於 (5,1,−1,0,0) 之 conjugacy 值
 C2 χ₃ = (3,−1,0,φ,1−φ)（φ=(1+√5)/2）；必須 ⟨χ₃,χ₃⟩ = 1（不可約）且 ⟨χ₃,χ₅⟩ = 0
 C3 ⟨χ,χ⟩ 一律以 ℚ(√5) 精確算（Fraction + √5 代數），禁浮點
 C4 維數公式：dim Inv(X⊗Y⊗Z) = (1/60)Σ_g χ_X(g)χ_Y(g)χ_Z(g)
 C5 固定子空間：dim V^H = (1/|H|)Σ_{h∈H} χ_V(h)
"""
import json, os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


# ---------- ℚ(√5) 精確算術（a + b√5） ----------
class Q5:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a, self.b = F(a), F(b)

    def __add__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __truediv__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        n = o.a * o.a - 5 * o.b * o.b
        return Q5((self.a * o.a - 5 * self.b * o.b) / n, (self.b * o.a - self.a * o.b) / n)

    def __eq__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return self.a == o.a and self.b == o.b

    def __repr__(self):
        return f"({self.a}{'+' if self.b >= 0 else '-'}{abs(self.b)}√5)"


def Q5n(a, b=0):
    return Q5(a, b)


PHI = Q5n(F(1, 2), F(1, 2))          # φ = (1+√5)/2
PSI = Q5n(F(1, 2), F(-1, 2))         # 1−φ = (1−√5)/2

# ---------- 群與共軛類 ----------
G3 = (4, 1, 0, 3, 2)
G5 = (3, 2, 4, 1, 0)


def pmul(a, b):
    return tuple(a[b[i]] for i in range(5))


def group():
    e = (0, 1, 2, 3, 4)
    seen = {e}
    fr = [e]
    while fr:
        nxt = []
        for x in fr:
            for g in (G3, G5):
                y = pmul(g, x)
                if y not in seen:
                    seen.add(y)
                    nxt.append(y)
        fr = nxt
    return sorted(seen)


def cycle_type(p):
    seen, cyc = set(), []
    for i in range(5):
        if i in seen:
            continue
        n, j = 0, i
        while j not in seen:
            seen.add(j)
            j = p[j]
            n += 1
        cyc.append(n)
    return tuple(sorted(cyc, reverse=True))


def order(p):
    e = (0, 1, 2, 3, 4)
    q, k = p, 1
    while q != e:
        q = pmul(q, p)
        k += 1
    return k


G = group()
classes = {}
for g in G:
    classes.setdefault(cycle_type(g), []).append(g)
# A₅ 之 5-cycle 分裂為兩個共軛類（各 12）：以 g 與 g² 是否共軛區分
five = classes.pop((5,), [])
if five:
    base = sorted(five)[0]
    # 直接：同類 ⟺ 存在 h 使 h g h⁻¹ = x；以共軛作用窮舉
    def conj(h, x):
        inv = [0] * 5
        for i, v in enumerate(h):
            inv[v] = i
        return pmul(pmul(h, x), tuple(inv))

    c1 = {conj(h, base) for h in G}
    c2 = set(five) - c1
    classes[(5, "a")] = sorted(c1)
    classes[(5, "b")] = sorted(c2)

sizes = {k: len(v) for k, v in classes.items()}
assert sum(sizes.values()) == 60, sizes

# ---------- χ₅ 由矩陣實算（驗 C1） ----------
R3m = [[0, 0, 0, 1, -1], [0, 0, 0, 0, -1], [1, 0, 0, 0, -1], [0, 0, 1, 0, -1], [0, 1, 0, 0, -1]]
R5m = [[0, 1, 0, 0, 0], [0, 0, 0, 1, 0], [1, 0, 0, 0, 0], [0, 0, 0, 0, 1], [0, 0, 1, 0, 0]]


def mmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(5)) for j in range(5)] for i in range(5)]


I5 = [[1 if i == j else 0 for j in range(5)] for i in range(5)]
mats = {tuple(map(tuple, I5)): I5}
fr = [tuple(map(tuple, I5))]
while fr:
    nxt = []
    for k in fr:
        M0 = [list(r) for r in k]
        for M in (R3m, R5m):
            M2 = mmul(M, M0)
            k2 = tuple(map(tuple, M2))
            if k2 in mats:
                continue
            mats[k2] = M2
            nxt.append(k2)
    fr = nxt
tr = {k: sum(M[i][i] for i in range(5)) for k, M in mats.items()}

# 以「排列 → 矩陣」由 BFS 字對應；此處只用其跡分佈（共軛類一致）
trace_profile = sorted(tr.values())
checks = []


def rec(cid, name, ok, detail):
    checks.append({"id": cid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {cid} {name}  | {detail}")


# C1：跡分佈必須為 5(×1)、1(×15)、−1(×20)、0(×24)
prof = {v: trace_profile.count(v) for v in set(trace_profile)}
rec("C1", "χ₅ 跡分佈 = 5,1,−1,0", prof.get(5, 0) == 1 and prof.get(1, 0) == 15 and prof.get(-1, 0) == 20 and prof.get(0, 0) == 24,
    f"分佈 {dict(sorted(prof.items()))}（期望 5:1、1:15、−1:20、0:24）")

# ---------- 特徵標（以類為鍵） ----------
CHI5 = {}
CHI5[(1, 1, 1, 1, 1)] = Q5n(5)
CHI5[(2, 2, 1)] = Q5n(1)
CHI5[(3, 1, 1)] = Q5n(-1)
CHI5[(5, "a")] = Q5n(0)
CHI5[(5, "b")] = Q5n(0)
CHI3 = {(1, 1, 1, 1, 1): Q5n(3), (2, 2, 1): Q5n(-1), (3, 1, 1): Q5n(0), (5, "a"): PHI, (5, "b"): PSI}


def ip(chi, psi):
    s = Q5n(0)
    for k in sizes:
        s = s + Q5n(sizes[k]) * chi[k] * psi[k]
    return s / Q5n(60)


rec("C2", "⟨χ₃,χ₃⟩ = 1 且 ⟨χ₃,χ₅⟩ = 0", ip(CHI3, CHI3) == Q5n(1) and ip(CHI3, CHI5) == Q5n(0),
    f"⟨χ₃,χ₃⟩ = {ip(CHI3, CHI3)}｜⟨χ₃,χ₅⟩ = {ip(CHI3, CHI5)}｜⟨χ₅,χ₅⟩ = {ip(CHI5, CHI5)}")

# ---------- 對稱／反對稱平方 ----------
def square_char(chi, sym=True):
    out = {}
    for k, els in classes.items():
        g = els[0]
        g2 = pmul(g, g)
        k2 = cycle_type(g2)
        if k2 == (5,):
            k2 = (5, "a") if g2 in set(classes[(5, "a")]) else (5, "b")
        v = (chi[k] * chi[k] + (Q5n(1) if sym else Q5n(-1)) * chi[k2]) / Q5n(2)
        out[k] = v
    return out


S2_5 = square_char(CHI5, True)
S2_3 = square_char(CHI3, True)
A2_3 = square_char(CHI3, False)


def dim_inv(*chis):
    s = Q5n(0)
    for k in sizes:
        p = Q5n(1)
        for c in chis:
            p = p * c[k]
        s = s + Q5n(sizes[k]) * p
    return s / Q5n(60)


I_A = dim_inv(CHI3, CHI3, S2_5)
I_B = dim_inv(S2_3, S2_5)
I_C = dim_inv(A2_3, S2_5)
rec("C3", "① Inv(V₃⊗V₃⊗Sym²V₅)", I_A == Q5n(3), f"I = {I_A}")
rec("C4", "② Inv(Sym²V₃⊗Sym²V₅)", I_B == Q5n(3), f"I = {I_B}")
rec("C5", "③ Inv(Λ²V₃⊗Sym²V₅)", I_C == Q5n(0), f"I = {I_C}（若 0 ⟹ Y 自動對稱）")

# ---------- 軸固定子空間（秩上界） ----------
def fixed_dim(chi, els):
    s = Q5n(0)
    for g in els:
        k = cycle_type(g)
        if k == (5,):
            k = (5, "a") if g in set(classes[(5, "a")]) else (5, "b")
        s = s + chi[k]
    return s / Q5n(len(els))


# 生成元及其幕：C₃ = ⟨g₃⟩、C₅ = ⟨g₅⟩；D₃ = ⟨g₃, 某階2元素⟩、D₅ = ⟨g₅, 某階2元素⟩
def powers(g):
    e = (0, 1, 2, 3, 4)
    out, q = [e], g
    while q != e:
        out.append(q)
        q = pmul(q, g)
    return out


C3g = powers(G3)
C5g = powers(G5)


def closure(gens):
    e = (0, 1, 2, 3, 4)
    S = {e}
    fr = [e]
    while fr:
        nxt = []
        for x in fr:
            for g in gens:
                y = pmul(g, x)
                if y not in S:
                    S.add(y)
                    nxt.append(y)
        fr = nxt
    return sorted(S)


def inv(p):
    o = [0] * 5
    for i, v in enumerate(p):
        o[v] = i
    return tuple(o)


# D₃ = ⟨階3元素, 階2元素⟩；D₅ = ⟨階5元素, 階2元素⟩（以閉包生成，非單向乘積）
def conj(h, x):
    return pmul(pmul(h, x), inv(h))


def normalizer_element(g, order_want=2):
    """找階 order_want 之元素 t 使 t g t⁻¹ ∈ ⟨g⟩（即 t 正規化 ⟨g⟩）。"""
    sub = set(powers(g))
    for t in G:
        if order(t) == order_want and conj(t, g) in sub:
            return t
    raise RuntimeError("no normalizer element")


t3 = normalizer_element(G3)
t5 = normalizer_element(G5)
D3g = closure([G3, t3])
D5g = closure([G5, t5])

rows = []
for name, els in (("C₃", C3g), ("C₅", C5g), ("D₃", D3g), ("D₅", D5g)):
    rows.append({"H": name, "|H|": len(els),
                 "sym": str(fixed_dim(S2_3, els)),
                 "full9": str((fixed_dim(square_char(CHI3, True), els) + fixed_dim(A2_3, els))),
                 })

out = {"script": "67_r62_k2_invariant_count.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks,
       "I_full": str(I_A), "I_sym": str(I_B), "I_antisym": str(I_C),
       "axis_bounds": rows}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "67_r62_k2_invariant_count.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
for r in rows:
    print("  ", r)
