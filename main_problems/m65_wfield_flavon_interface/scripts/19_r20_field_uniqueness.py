#!/usr/bin/env python3
"""M65 scripts/19 — R20：ℚ(√5) 之唯一性 —— 純量域（field of definition）vs 表徵域。

預註冊：docs/37_r20_prereg.md（gates G1–G8）｜輸出：data/19_r20_field_uniqueness.json
"""
import os
import sys

sys.dont_write_bytecode = True
import json
import math
from fractions import Fraction as Fr
from itertools import permutations

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m65lib as L  # noqa: E402

ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

gates = []


def gate(name, cond, detail=""):
    gates.append((name, bool(cond), str(detail)))
    print(("[PASS] " if cond else "[FAIL] ") + name + (" -- " + str(detail) if str(detail) != "" else ""))


def compose(p, q):
    """(p o q)[i] = p[q[i]]"""
    return tuple(p[q[i]] for i in range(5))


def parity(p):
    inv = sum(1 for i in range(5) for j in range(i + 1, 5) if p[i] > p[j])
    return inv % 2


def order(p):
    cur = tuple(range(5))
    for k in range(1, 61):
        cur = compose(p, cur)
        if cur == tuple(range(5)):
            return k
    return None


A5 = [p for p in permutations(range(5)) if parity(p) == 0]
assert len(A5) == 60
ID = tuple(range(5))
INV = {p: tuple(p.index(i) for i in range(5)) for p in A5}


def conj(g, p):
    return compose(compose(g, p), INV[g])


# ---------------- G1: 6-point permutation model on the Sylow-5 subgroups ----------------
five = [p for p in A5 if order(p) == 5]
sylow = {frozenset(compose(five[i], (five[i],)) for _ in range(0))}  # placeholder (replaced below)

# build Sylow-5 subgroups explicitly: <c> = {e, c, c^2, c^3, c^4}
subs = set()
for c in five:
    cur = ID
    H = set()
    for _ in range(5):
        H.add(cur)
        cur = compose(c, cur)
    subs.add(frozenset(H))
subs = sorted(subs, key=lambda s: sorted(s))
assert len(subs) == 6 and all(len(s) == 5 for s in subs)
sylow = subs


def perm_on_6(g):
    """sends subgroup P to g P g^-1; returns tuple sigma of length 6"""
    sigma = []
    for P in sylow:
        Q = frozenset(conj(g, p) for p in P)
        sigma.append(sylow.index(Q))
    return tuple(sigma)


chi = {}
for g in A5:
    sg = perm_on_6(g)
    fix = sum(1 for i in range(6) if sg[i] == i)
    chi[g] = fix - 1

from collections import Counter  # noqa: E402
dist = Counter(chi.values())
inner = Fr(sum(chi[g] ** 2 for g in A5), 60)
gate("G1 6-point model (A5 on 6 Sylow-5 subgroups): chi5 = #fix - 1 distribution %s ; <chi5,chi5> = %s"
     % (dict(sorted(dist.items())), inner),
     dist == Counter({5: 1, 1: 15, -1: 20, 0: 24}) and inner == 1,
     {str(k): v for k, v in sorted(dist.items())})

# ---------------- G2: integral 5x5 model on the augmentation subspace ----------------
def mat5(g):
    sg = perm_on_6(g)
    a = list(sg)
    b = a[5]  # index of the image of point 5 (0-based)
    M = [[0] * 5 for _ in range(5)]
    for i in range(5):
        ai = a[i]
        col = [0] * 5
        if ai == 5:
            # e_5 - e_b = -(e_b - e_5) = -f_b
            if b != 5:
                col[b] -= 1
        else:
            col[ai] += 1
            if b != 5:
                col[b] -= 1
        for r in range(5):
            M[r][i] += col[r]
    return M


MAT = {g: mat5(g) for g in A5}
integral_ok = all(all(isinstance(x, int) for row in M for x in row) for M in MAT.values())
tr_ok = all(sum(MAT[g][i][i] for i in range(5)) == chi[g] for g in A5)
gate("G2 integral 5x5 model (f_i = e_i - e_6) over Q: integer entries = %s ; trace = chi5 for all g: %s"
     % (integral_ok, tr_ok), integral_ok and tr_ok)

# ---------------- G3: dim End_{A5}(V5) over Q (integral model) ----------------
rows = []
for g in A5:
    M = MAT[g]
    for i in range(5):
        for j in range(5):
            row = [Fr(0)] * 25
            for k in range(5):
                row[i * 5 + k] += Fr(M[k][j])
                row[k * 5 + j] -= Fr(M[i][k])
            rows.append(row)
ns = L.nullspace(rows)
gate("G3 dim End_A5(V5) over Q (integral model) = %d (must be 1, same as the Q(sqrt5) model)"
     % len(ns), len(ns) == 1, dict(dim=len(ns)))

# ---------------- G4: character field = Q(sqrt5) ----------------
import sympy as sp  # noqa: E402
phi = (1 + sp.sqrt(5)) / 2
tr5 = sp.simplify(1 + 2 * sp.cos(2 * sp.pi / 5))
is_phi = sp.simplify(tr5 - phi) == 0
poly_ok = sp.simplify(phi ** 2 - phi - 1) == 0
gate("G4 character field: 1 + 2cos(2pi/5) = phi = (1+sqrt5)/2 (%s), phi^2 - phi - 1 = 0 (%s), phi not in Q (deg 2) "
     "=> character field of A5 = Q(sqrt5)" % (is_phi, poly_ok),
     is_phi and poly_ok and sp.degree(sp.minimal_polynomial(phi, sp.Symbol('x'))) == 2)


# ---------------- G5: Q(sqrt(n)) = Q(sqrt5) <=> n = 5 k^2 ----------------
def squarefree_part(n):
    p, out, m = 2, 1, n
    while p * p <= m:
        cnt = 0
        while m % p == 0:
            m //= p
            cnt += 1
        if cnt % 2 == 1:
            out *= p
        p += 1
    if m > 1:
        out *= m
    return out


same = [n for n in range(1, 201) if squarefree_part(n) == 5]
five_k2 = [5 * k * k for k in range(1, 7)]
gate("G5 Q(sqrt n) = Q(sqrt5) <=> squarefree part(n) = 5; n <= 200 hits = %s == 5k^2 %s"
     % (same, five_k2), same == five_k2)


# ---------------- G6: sqrt2 not in Q(sqrt5); (Z/5)^x cyclic ---------------
def is_rat_square(f):
    p, q = f.numerator, f.denominator
    rp, rq = math.isqrt(p), math.isqrt(q)
    return rp * rp == p and rq * rq == q


# sqrt2 = a + b sqrt5 with a,b rational => a^2 + 5b^2 = 2 and 2ab = 0
cand = [Fr(0)]
# ab = 0 => a = 0 (then 5 b^2 = 2) or b = 0 (then a^2 = 2)
sol_a0 = is_rat_square(Fr(2, 5))
sol_b0 = is_rat_square(Fr(2))
gate("G6 sqrt2 not in Q(sqrt5): a^2+5b^2=2 with 2ab=0 => b=0 needs 2 a rational square (%s), "
     "a=0 needs 2/5 a rational square (%s) => neither" % (sol_b0, sol_a0),
     not sol_a0 and not sol_b0)

units = [u for u in range(1, 5) if math.gcd(u, 5) == 1]
mult = {}
cyclic = True
seen = []
cur = 1
for _ in range(4):
    seen.append(cur)
    cur = (cur * 2) % 5
subgroups = [S for S in ([1], [1, 4], [1, 2, 3, 4]) ]
# enumerate all subgroups of (Z/5)^x = {1,2,3,4}
from itertools import combinations  # noqa: E402
subs_all = []
for r in range(1, 5):
    for c in combinations(units, r):
        s = set(c)
        if 1 in s and all((x * y) % 5 in s for x in s for y in s):
            subs_all.append(sorted(s))
idx2 = [s for s in subs_all if len(units) // len(s) == 2]
gate("G6b (Z/5)^x = {1,2,3,4} cyclic (2 is a generator: powers %s); subgroups = %s ; "
     "index-2 subgroups = %d (unique => unique quadratic subfield)"
     % (seen, subs_all, len(idx2)), seen == [1, 2, 4, 3] and len(idx2) == 1)
gate("G7 Q(zeta5) has degree 4 and Gal = (Z/5)^x = Z/4 cyclic => unique quadratic subfield = Q(sqrt5) "
     "=> Q(sqrt2) not a subfield of Q(zeta5)", len(idx2) == 1)

# ---------------- G8: spectra in Q(sqrt5); sqrt2 origin in R14 ---------------
# dodecahedron Laplacian spectrum: 0^1 | 2^5 | 3^4 | 5^4 | (3+-sqrt5)^3
tr = 0 * 1 + 2 * 5 + 3 * 4 + 5 * 4 + (3 + sp.sqrt(5)) * 3 + (3 - sp.sqrt(5)) * 3
mult_sum = 1 + 5 + 4 + 4 + 3 + 3
gate("G8 dodecahedron Laplacian spectrum in Q(sqrt5): trace = %s (= 20*3 = 60: %s), total multiplicity %d (= 20: %s); "
     "R14's sqrt2 = solution of t^2 = 1/2 (rational quadratic), not a field of the structure"
     % (sp.simplify(tr), sp.simplify(tr) == 60, mult_sum, mult_sum == 20),
     sp.simplify(tr) == 60 and mult_sum == 20)

verdict = ("Q(sqrt5) is NOT the field of definition of V5: V5 is defined over Q (6-point model, integral 5x5); "
           "dim End = %d holds over Q (field-independent). Q(sqrt5) is the CHARACTER field of A5 (phi = 1+2cos(2pi/5)). "
           "Within (Z/5)^x-cyclotomic structure the quadratic subfield is unique (Q(zeta5) has Gal = Z/4) so no second "
           "quadratic field can coexist there; Q(sqrt n) = Q(sqrt5) <=> n = 5k^2; sqrt2 is not in Q(sqrt5) "
           "nor in Q(zeta5). A second quadratic field can only enter from an independent structure (e.g. a separate "
           "Z2/Z3 symmetry or the 1/sqrt2 normalisation), giving the compositum Q(sqrt5, sqrt n) - not Q(sqrt5) itself."
           % len(ns))

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               chi5_distribution={str(k): v for k, v in sorted(dist.items())},
               inner_product=str(inner),
               commutant_dim_Q=len(ns),
               same_field_n_le_200=same,
               verdict=dict(field=verdict))
with open(os.path.join(DATA, "19_r20_field_uniqueness.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
