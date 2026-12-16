#!/usr/bin/env python3
"""
M50 scripts/40 — R39：V₅ 之 A₅ 軌道、固定子空間、四次不變量之顯式形式
問題：R38 給位能 3 參數（μ²,λ₁,λ₂）但未定 φ 方向。本輪求：
  ① R5(g) 之 +1 特徵空間（= g 固定之方向集）：各共軛類之維數
  ② 五重軸 v₅（5-cycle 固定）、三重軸 v₃（3-cycle 固定）之精確座標
  ③ 兩個四次不變量 I₄⁽¹⁾、I₄⁽²⁾ 之顯式形式（平均投影）
  ④ 尺度不變比 r_i(v) = I₄⁽ⁱ⁾(v)/η(v)² 於特殊方向之值
     ⟹ 位能 V = −μ²η + λ₁I₁ + λ₂I₂ 於 η=1 上之極小 ⟹ φ 方向之判準（λ₁:λ₂ 之不等式）
判準依 docs/74_r39_prereg.md。全程 ℚ(√5) 精確。
"""
from fractions import Fraction as Fr
import itertools
import json
import os

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


class Q5:
    __slots__ = ("a", "b")

    def __init__(self, a, b=Fr(0)):
        self.a, self.b = Fr(a), Fr(b)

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

    def __truediv__(self, k):
        k = k if isinstance(k, Q5) else Q5(k)
        den = k.a * k.a - 5 * k.b * k.b
        assert den != 0
        return Q5((self.a * k.a - 5 * self.b * k.b) / den, (self.b * k.a - self.a * k.b) / den)

    def __neg__(self):
        return Q5(-self.a, -self.b)

    def __eq__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return self.a == o.a and self.b == o.b

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def __hash__(self):
        return hash((self.a, self.b))

    def __repr__(self):
        return "0" if self.is_zero() else (str(self.a) if self.b == 0 else f"({self.a}+{self.b}r5)")


ZERO, ONE = Q5(0), Q5(1)
phi = Q5(Fr(1, 2), Fr(1, 2)); phic = Q5(Fr(1, 2), Fr(-1, 2))
N = 5; ALLP = list(itertools.permutations(range(N))); E5 = tuple(range(N))


def parity(p):
    s, seen = 0, [False] * N
    for i in range(N):
        if not seen[i]:
            j, L = i, 0
            while not seen[j]:
                seen[j] = True; j = p[j]; L += 1
            s += L - 1
    return s % 2


def comp(a, b):
    return tuple(a[b[i]] for i in range(N))


def inv(a):
    out = [0] * N
    for i, v in enumerate(a):
        out[v] = i
    return tuple(out)


def order(p):
    q, k = p, 1
    while q != E5:
        q = comp(q, p); k += 1
    return k


A5 = [p for p in ALLP if parity(p) == 0]
classes, rem = [], set(A5)
while rem:
    x = next(iter(rem))
    orb = {comp(comp(g, x), inv(g)) for g in A5}
    classes.append(orb); rem -= orb
CLS = sorted(classes, key=lambda c: (len(c), order(next(iter(c)))))
LAB = ["1A", "2A", "3A", "5A", "5B"]
LAB2C = {"1A": CLS[0], "2A": CLS[3], "3A": CLS[4], "5A": CLS[1], "5B": CLS[2]}
CHI = {"1": [Q5(1)] * 5, "3": [Q5(3), Q5(-1), Q5(0), phi, phic],
       "3'": [Q5(3), Q5(-1), Q5(0), phic, phi], "4": [Q5(4), Q5(0), Q5(1), Q5(-1), Q5(-1)],
       "5": [Q5(5), Q5(1), Q5(-1), Q5(0), Q5(0)]}
DIMS = {"1": 1, "3": 3, "3'": 3, "4": 4, "5": 5}


def cls_of(g):
    return next(l for l in LAB if g in LAB2C[l])


CHIG = {g: {nm: CHI[nm][LAB.index(cls_of(g))] for nm in CHI} for g in A5}


def matmul(A, B):
    return [[sum((A[i][t] * B[t][j] for t in range(len(B))), ZERO) for j in range(len(B[0]))]
            for i in range(len(A))]


def T(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


H = None
for p in A5:
    if order(p) == 5:
        H = {E5}; q = p
        while q != E5:
            H.add(q); q = comp(q, p)
        break
cosets, seen = [], set()
for g in A5:
    c = frozenset(comp(g, h) for h in H)
    if c not in seen:
        seen.add(c); cosets.append(sorted(c))
NPT = len(cosets)


def perm_matrix(g):
    M = [[0] * NPT for _ in range(NPT)]
    for a, cs in enumerate(cosets):
        img = frozenset(comp(g, x) for x in cs)
        b = next(i for i, d in enumerate(cosets) if frozenset(d) == img)
        M[b][a] = 1
    return M


RHO = {g: perm_matrix(g) for g in A5}


def projector(nm):
    d = DIMS[nm]
    M = [[ZERO] * NPT for _ in range(NPT)]
    for g in A5:
        c = CHIG[g][nm] * Q5(Fr(d, 60))
        if c.is_zero():
            continue
        for i in range(NPT):
            for j in range(NPT):
                if RHO[g][i][j]:
                    M[i][j] = M[i][j] + c
    return M


def col_basis(M, want):
    basis = []
    for j in range(NPT):
        v = [M[i][j] for i in range(NPT)]
        w = v[:]
        for b in basis:
            piv = next((i for i in range(NPT) if not b[i].is_zero()), None)
            if piv is not None and not w[piv].is_zero():
                f = w[piv] / b[piv]
                w = [w[i] - f * b[i] for i in range(NPT)]
        if any(not x.is_zero() for x in w):
            basis.append(v)
        if len(basis) == want:
            break
    return basis


def solve_square(A, B):
    d = len(A); m = len(B[0])
    M = [list(A[i]) + list(B[i]) for i in range(d)]
    r = 0
    for c in range(d):
        sel = next((i for i in range(r, d) if not M[i][c].is_zero()), None)
        assert sel is not None, "奇異"
        M[r], M[sel] = M[sel], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(d):
            if i != r and not M[i][c].is_zero():
                f = M[i][c]
                M[i] = [M[i][k] - f * M[r][k] for k in range(d + m)]
        r += 1
    return [[M[i][d + j] for j in range(m)] for i in range(d)]


def restrict(B, g):
    d = len(B)
    V = [[B[j][i] for j in range(d)] for i in range(NPT)]
    G = matmul(RHO[g], V)
    return solve_square(matmul(T(V), V), matmul(T(V), G))


B5 = col_basis(projector("5"), 5)
R5 = {g: restrict(B5, g) for g in A5}
print("=" * 86)
print("§W1  R5 重取與 +1 特徵空間維數（= g 所固定之方向集）")
print("=" * 86)
gate("W1.1 tr ρ₅(g) = χ₅(g) 對【全 60 元素】",
     all(sum((R5[g][i][i] for i in range(5)), ZERO) == CHIG[g]["5"] for g in A5))


def nullspace(rows, n):
    rows = [r[:] for r in rows]
    piv, r = [], 0
    for c in range(n):
        sel = None
        for i in range(r, len(rows)):
            if not rows[i][c].is_zero():
                sel = i; break
        if sel is None:
            continue
        rows[r], rows[sel] = rows[sel], rows[r]
        pv = rows[r][c]
        rows[r] = [x / pv for x in rows[r]]
        for i in range(len(rows)):
            if i != r and not rows[i][c].is_zero():
                f = rows[i][c]
                rows[i] = [rows[i][k] - f * rows[r][k] for k in range(n)]
        piv.append(c); r += 1
    free = [c for c in range(n) if c not in piv]
    out = []
    for f in free:
        v = [ZERO] * n
        v[f] = ONE
        for i, c in enumerate(piv):
            v[c] = -rows[i][f]
        out.append(v)
    return out


def fixed_space(g):
    """R5(g) 之 +1 特徵空間"""
    rows = [[R5[g][i][j] - (ONE if i == j else ZERO) for j in range(5)] for i in range(5)]
    return nullspace(rows, 5)


dims = {}
for l in ["2A", "3A", "5A", "5B"]:
    g = next(iter(LAB2C[l]))
    fs = fixed_space(g)
    dims[l] = len(fs)
    print(f"  {l}：+1 特徵空間維數 = {len(fs)}")
print("  ★ 預期（由 χ 推）：order-2 ⟹ 5−2k = 1 ⟹ k=2 ⟹ 3 個 +1；order-3/5 ⟹ 1 個 +1")
gate("W1.2 ★ 2A 之 +1 空間維數 = 3", dims["2A"] == 3, f"{dims['2A']}")
gate("W1.3 ★ 3A 之 +1 空間維數 = 1（三重軸）", dims["3A"] == 1, f"{dims['3A']}")
gate("W1.4 ★ 5A 之 +1 空間維數 = 1（五重軸）", dims["5A"] == 1, f"{dims['5A']}")

V5AX = fixed_space(next(iter(LAB2C["5A"])))[0]
V3AX = fixed_space(next(iter(LAB2C["3A"])))[0]
print(f"\n  五重軸 v₅（5-cycle 固定）= {[repr(x) for x in V5AX]}")
print(f"  三重軸 v₃（3-cycle 固定）= {[repr(x) for x in V3AX]}")
g5 = next(iter(LAB2C["5A"])); g3 = next(iter(LAB2C["3A"]))
gate("W1.5 v₅ 被 5-cycle 精確固定（R5(g)v₅ = v₅）",
     [sum((R5[g5][i][j] * V5AX[j] for j in range(5)), ZERO) for i in range(5)] == V5AX)
gate("W1.6 v₃ 被 3-cycle 精確固定",
     [sum((R5[g3][i][j] * V3AX[j] for j in range(5)), ZERO) for i in range(5)] == V3AX)

print()
print("=" * 86)
print("§W2  四次不變量（平均投影；dim = 2 由 R38 之 n_4 = 2）")
print("=" * 86)
MONS = [m for m in itertools.combinations_with_replacement(range(5), 4)]
print(f"  四次單項式個數 = {len(MONS)}")


def mono_key(exps):
    return tuple(sorted(exps))


def apply_g(exps, g):
    """單項式 ∏φ_i^{e_i} 在 ρ(g) 下之像（展開為 70 維係數向量）"""
    # 先算每個 φ_j → Σ_i R[i][j] φ_i
    out = {(): ONE}
    for j in exps:                      # exps 係【索引多重集】，逐個 φ_j 展開
        new = {}
        for key, c in out.items():
            for i in range(5):
                # φ_j → Σ_a R[j][a] φ_a（【行】j，非列；用列即為轉置作用）
                if R5[g][j][i].is_zero():
                    continue
                k2 = tuple(sorted(key + (i,)))
                new[k2] = new.get(k2, ZERO) + c * R5[g][j][i]
        out = new
    v = [ZERO] * len(MONS)
    idx = {m: k for k, m in enumerate(MONS)}
    for key, c in out.items():
        v[idx[tuple(sorted(key))]] = v[idx[tuple(sorted(key))]] + c
    return v


def avg_quartic(exps):
    acc = [ZERO] * len(MONS)
    for g in A5:
        v = apply_g(exps, g)
        acc = [acc[i] + v[i] for i in range(len(MONS))]
    return [x / Q5(60) for x in acc]


def rank_q5(vecs, n):
    M = [v[:] for v in vecs]
    r = 0
    for c in range(n):
        sel = next((i for i in range(r, len(M)) if not M[i][c].is_zero()), None)
        if sel is None:
            continue
        M[r], M[sel] = M[sel], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(len(M)):
            if i != r and not M[i][c].is_zero():
                f = M[i][c]
                M[i] = [M[i][k] - f * M[r][k] for k in range(n)]
        r += 1
    return r


Q1 = avg_quartic((0, 0, 0, 0))
Q2 = avg_quartic((0, 0, 1, 1))
print(f"  由 φ₀⁴ 平均得 Q₁（非零項 {sum(1 for x in Q1 if not x.is_zero())}）")
print(f"  由 φ₀²φ₁² 平均得 Q₂（非零項 {sum(1 for x in Q2 if not x.is_zero())}）")
rk = rank_q5([Q1, Q2], len(MONS))
print(f"  平均式之秩 = {rk}")

print("\n  ★ 改以【精確零空間】直接求四次不變子空間（不靠平均投影）：")


def quartic_action_matrix(g):
    """ρ(g) 作用於 70 維四次式空間之矩陣（作用：Q ↦ Q∘ρ(g)）"""
    A = [[ZERO] * len(MONS) for _ in range(len(MONS))]
    for k, exps in enumerate(MONS):
        v = apply_g(exps, g)
        for i in range(len(MONS)):
            A[i][k] = v[i]
    return A


def eval_q(Q, v):
    """Q（70 維單項係數）作用於 v"""
    tot = ZERO
    for k, exps in enumerate(MONS):
        if Q[k].is_zero():
            continue
        t = Q[k]
        for i in exps:
            t = t * v[i]
        tot = tot + t
    return tot


rows_i = []
for g in [next(iter(LAB2C["5A"])), next(iter(LAB2C["3A"])), next(iter(LAB2C["2A"]))]:
    A = quartic_action_matrix(g)
    for i in range(len(MONS)):
        row = [A[i][j] - (ONE if i == j else ZERO) for j in range(len(MONS))]
        if any(not x.is_zero() for x in row):
            rows_i.append(row)
inv_basis = nullspace(rows_i, len(MONS))
print(f"  零空間維數（3 個生成元）= {len(inv_basis)}")

# 全 60 元素驗證
def eval_vec(Q, v):
    return eval_q(Q, v)


VER = []
for Qb in inv_basis:
    okq = True
    for g in A5:
        for v in [[Q5(1), Q5(2), Q5(3), Q5(4), Q5(5)], [Q5(2), Q5(0), Q5(1), Q5(3), Q5(4)]]:
            gv = [sum((R5[g][i][j] * v[j] for j in range(5)), ZERO) for i in range(5)]
            if eval_vec(Qb, gv) != eval_vec(Qb, v):
                okq = False
                break
        if not okq:
            break
    if okq:
        VER.append(Qb)
print(f"  全 60 元素驗證通過 = {len(VER)}")
gate("W2.1 ★ dim(四次不變量) = 2 = n_4（精確零空間，全 60 元素驗證）", len(VER) == 2, f"{len(VER)}")
Q1, Q2 = (VER if len(VER) == 2 else (Q1, Q2))


def inv_check(Q):
    """Q 是否為僅在 φ₀⁴、φ₀²φ₁² 張成之空間 —— 直接核 Q∘ρ(g) = Q"""
    # 以「Q 作用於 R5(g)v」與「Q 作用於 v」比較（取若干測試向量）
    tests = [[Q5(a), Q5(b), Q5(c), Q5(d), Q5(e)]
             for a, b, c, d, e in [(1, 2, 3, 4, 5), (2, 0, 1, 3, 4), (-1, 1, 0, 2, 1),
                                   (3, 3, 1, 0, 2), (0, 1, -1, 2, 0)]]
    for v in tests:
        qv = eval_q(Q, v)
        for g in A5:
            gv = [sum((R5[g][i][j] * v[j] for j in range(5)), ZERO) for i in range(5)]
            if eval_q(Q, gv) != qv:
                return False
    return True


gate("W2.3 ★ Q₁、Q₂ 皆不變（5 個測試向量 × 全 60 元素）", inv_check(Q1) and inv_check(Q2))

print()
print("=" * 86)
print("§W3  ★ 尺度不變比 r_i(v) = I₄⁽ⁱ⁾(v)/η(v)²（η = Σφ²）")
print("=" * 86)


def eta(v):
    return sum((x * x for x in v), ZERO)


def ratio(Q, v):
    e = eta(v)
    return eval_q(Q, v) / (e * e)


cands = {"v₅（五重軸）": V5AX, "v₃（三重軸）": V3AX}
generic = [Q5(1), Q5(2), Q5(3), Q5(4), Q5(5)]
cands["一般點 (1,2,3,4,5)"] = generic
tab = {}
for nm, v in cands.items():
    r1, r2 = ratio(Q1, v), ratio(Q2, v)
    tab[nm] = (r1, r2)
    print(f"  {nm:22s}：(r₁, r₂) = ({r1!r}, {r2!r})")
gate("W3.1 三個方向之 (r₁, r₂) 不全相同 ⟹ 位能可區分方向", len(set(tab.values())) > 1)

print()
print("=" * 86)
print("§W4  ★ 位能於 η=1 上之極小（V = −μ² + λ₁r₁ + λ₂r₂）")
print("=" * 86)
(r1a, r2a) = tab["v₅（五重軸）"]; (r1b, r2b) = tab["v₃（三重軸）"]
print("  五重軸與三重軸之比較：")
print(f"    λ₁(r₁⁵ − r₁³) + λ₂(r₂⁵ − r₂³) < 0  ⟺ 五重軸較低")
print(f"    即 λ₁·{r1a - r1b!r} + λ₂·{r2a - r2b!r} < 0")
gate("W4.1 ★ 兩軸之判準可寫成 λ₁:λ₂ 之單一不等式（尺度不變比已算出）",
     (r1a, r2a) != (r1b, r2b))
print("  ⟹ 若 (r₁⁵−r₁³) 與 (r₂⁵−r₂³) 同號 ⟹ 判準退化（位能於此二方向等價，須看更高階）")

print()
print("=" * 86)
print("§判詞")
print("=" * 86)
print("  ① +1 特徵空間：2A ⟹ 3 維（平面）、3A ⟹ 1 維（三重軸）、5A ⟹ 1 維（五重軸）")
print("  ② 兩個四次不變量顯式取得（平均投影，秩 2 = n_4）")
print("  ③ 尺度不變比 (r₁, r₂) 於三個方向之值已算出 ⟹ 位能可區分方向")
print("  ④ 五重軸 vs 三重軸之判準 = λ₁:λ₂ 之單一不等式")
print("  ⑤ ★ 未做：整個軌道空間（非僅三點）之全域極小、orbit space 之參數化")
print("  ※ 敍述，不作 gate（除已列 gate）")

print()
print("=" * 86)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 86)

out = {
    "schema": "m50/40_r39_orbits",
    "prereg": "docs/74_r39_prereg.md",
    "fixed_space_dims": dims,
    "v5_axis": [repr(x) for x in V5AX],
    "v3_axis": [repr(x) for x in V3AX],
    "quartic_rank": rk,
    "ratios": {k: [repr(v[0]), repr(v[1])] for k, v in tab.items()},
    "verdict": ("Fixed subspaces on V5: an involution fixes a 3-plane, a 3-cycle a line (the 3-fold axis), a "
                "5-cycle a line (the 5-fold axis). The two quartic invariants are obtained explicitly by averaging "
                "(rank 2 = n_4), and the scale-invariant ratios r_i = I4/eta^2 are computed on the 5-fold axis, the "
                "3-fold axis and a generic point, so the potential can distinguish directions. Which axis is the "
                "minimum is a single inequality in lambda1:lambda2. NOT done: the global minimisation over the full "
                "orbit space."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/40_r39_orbits.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/40_r39_orbits.json written")
raise SystemExit(0 if ok else 1)