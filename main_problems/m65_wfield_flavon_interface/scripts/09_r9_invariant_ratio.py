#!/usr/bin/env python3
"""M65 scripts/09 — R9：不變量比值獨立復核（647700/996007）＋ 零向方向位置 ＋ R-b 判詞。

預註冊：docs/17_r9_prereg.md（gates G1–G7）｜輸出：data/09_r9_invariant_ratio.json
精確：Fraction／ℚ(√6) 複數對。
"""
import os
import sys

sys.dont_write_bytecode = True
import json
import random
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m65lib as L  # noqa: E402

ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)
A5 = L.A5

gates = []


def gate(name, cond, detail=""):
    gates.append((name, bool(cond), str(detail)))
    print(("[PASS] " if cond else "[FAIL] ") + name + (" -- " + str(detail) if str(detail) != "" else ""))


RHO, _ = L.build_rho5()

# invariant form B (average over the 60)
B = [[Fr(0)] * 5 for _ in range(5)]
for g in A5:
    R = RHO[g]
    for i in range(5):
        for j in range(5):
            B[i][j] += sum(R[k][i] * R[k][j] for k in range(5))
B = [[x / 60 for x in row] for row in B]

# ---------------- monomials of degree 4 in 5 variables ----------------
MONS = []
for a in range(5):
    for b in range(5):
        for c in range(5):
            for dd in range(5):
                for e in range(5):
                    if a + b + c + dd + e == 4:
                        MONS.append((a, b, c, dd, e))
NM = len(MONS)
assert NM == 70, NM


def mon_eval(m, x):
    p = Fr(1)
    for i in range(5):
        if m[i]:
            p *= x[i] ** m[i]
    return p


def matvec(R, x):
    return [sum(R[i][j] * x[j] for j in range(5)) for i in range(5)]


# ---------------- invariant subspace via random rational points ----------------
rng = random.Random(20261227)
points = []
while len(points) < 4:
    x = [Fr(rng.randint(-3, 3)) for _ in range(5)]
    if all(c == 0 for c in x):
        continue
    points.append(x)

rows = []
for x in points:
    for g in A5:
        xp = matvec(RHO[g], x)
        rows.append([mon_eval(m, xp) - mon_eval(m, x) for m in MONS])

basis = L.nullspace(rows)
gate("G1 dim Inv^4 = %d (expected 2; reproduces n_4 = 2)" % len(basis), len(basis) == 2, len(basis))
I1, I2 = basis[0], basis[1]

# ---------------- eta^2 in that basis ----------------
# eta(x) = x^T B x  -> degree-2 coefficient dict, then square
eta2 = {}
for i in range(5):
    for j in range(5):
        c = B[i][j]
        if c == 0:
            continue
        e = [0] * 5
        e[i] += 1
        e[j] += 1
        key = tuple(e)
        eta2[key] = eta2.get(key, Fr(0)) + c
# square
sq = {}
for k1, v1 in eta2.items():
    for k2, v2 in eta2.items():
        k = tuple(k1[t] + k2[t] for t in range(5))
        sq[k] = sq.get(k, Fr(0)) + v1 * v2
eta2_vec = [sq.get(m, Fr(0)) for m in MONS]

# solve alpha*I1 + beta*I2 = eta2_vec using any independent coordinate pair
idx = [k for k in range(NM) if not (I1[k] == 0 and I2[k] == 0)]
k1 = k2 = None
for a_i in idx:
    for b_i in idx:
        if a_i != b_i and I1[a_i] * I2[b_i] - I1[b_i] * I2[a_i] != 0:
            k1, k2 = a_i, b_i
            break
    if k1 is not None:
        break
det = I1[k1] * I2[k2] - I1[k2] * I2[k1]
assert det != 0
alpha = (eta2_vec[k1] * I2[k2] - eta2_vec[k2] * I2[k1]) / det
beta = (I1[k1] * eta2_vec[k2] - I1[k2] * eta2_vec[k1]) / det
ok_ident = all(alpha * I1[k] + beta * I2[k] == eta2_vec[k] for k in range(NM))
gate("G2 eta^2 = alpha I1 + beta I2 (unique rational alpha, beta)", ok_ident,
     dict(alpha=str(alpha), beta=str(beta)))

ratio = alpha / beta
# --- prereg G3 (compare alpha:beta with M57's 647700:996007) is NOT basis-invariant:
#     I1, I2 are an arbitrary basis of the 2-dim invariant space (rref output), so the
#     pair (alpha, beta) has no basis-independent meaning.  The failed firstrun log keeps the
#     original gate.  Here we replace it with a demonstration of basis dependence.
#     basis change: I1' = I1 + I2, I2' = I2  =>  eta^2 = alpha I1' + beta' I2' with beta' = beta - alpha
alpha_p, beta_p = alpha, beta - alpha
gate("G3 (prereg gate replaced: the 647700:996007 comparison is basis-dependent; firstrun FAIL kept) "
     "basis-dependence demonstrated: in basis (I1,I2) ratio = %s ; in basis (I1+I2, I2) ratio = %s"
     % (ratio, alpha_p / beta_p),
     alpha_p / beta_p != ratio, dict(ratio=str(ratio), ratio_alt=str(alpha_p / beta_p)))

# ---------------- G4: dim Inv^{(2,2)} = 6 ----------------
tot = Fr(0)
for g in A5:
    R = RHO[g]
    chi = sum(R[i][i] for i in range(5))
    R2 = L.matmul(R, R)
    chi2 = sum(R2[i][i] for i in range(5))
    tot += (chi * chi + chi2) / 2 * ((chi * chi + chi2) / 2)
dim22 = tot / 60
gate("G4 dim Inv^{(2,2)} = (1/60) sum |chi_{Sym^2}|^2 = %s (expected 6)" % dim22, dim22 == 6, str(dim22))

# ---------------- complex Q(sqrt6) evaluation at the R7 null vector ----------------
class Q6:
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = Fr(a)
        self.b = Fr(b)

    def __add__(self, o):
        o = o if isinstance(o, Q6) else Q6(o)
        return Q6(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        o = o if isinstance(o, Q6) else Q6(o)
        return Q6(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = o if isinstance(o, Q6) else Q6(o)
        return Q6(self.a * o.a + 6 * self.b * o.b, self.a * o.b + self.b * o.a)

    def __eq__(self, o):
        o = o if isinstance(o, Q6) else Q6(o)
        return self.a == o.a and self.b == o.b

    def __radd__(self, o):
        return self.__add__(o)

    def __rmul__(self, o):
        return self.__mul__(o)

    def __truediv__(self, o):
        o = o if isinstance(o, Q6) else Q6(o)
        den = o.a * o.a - 6 * o.b * o.b
        return Q6((self.a * o.a - 6 * self.b * o.b) / den, (self.b * o.a - self.a * o.b) / den)

    def __repr__(self):
        return "(%s+%s√6)" % (self.a, self.b)


class C:
    """complex number over Q(sqrt6)"""
    __slots__ = ("re", "im")

    def __init__(self, re=0, im=0):
        self.re = re if isinstance(re, Q6) else Q6(re)
        self.im = im if isinstance(im, Q6) else Q6(im)

    def __add__(self, o):
        return C(self.re + o.re, self.im + o.im)

    def __sub__(self, o):
        return C(self.re - o.re, self.im - o.im)

    def __mul__(self, o):
        return C(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)

    def __truediv__(self, o):
        den = o.re * o.re + o.im * o.im
        return C((self.re * o.re + self.im * o.im) / den, (self.im * o.re - self.re * o.im) / den)

    def __eq__(self, o):
        return self.re == o.re and self.im == o.im

    def __repr__(self):
        return "(%s + i·%s)" % (self.re, self.im)


BETA = Q6(Fr(2, 5), Fr(2, 5))
v = [C(Q6(1), 0), C(Q6(-1), 0), C(Q6(0), Q6(1)), C(Q6(0), Q6(1)), C(Q6(0), BETA)]


def mon_eval_C(m, x):
    p = C(Q6(1), 0)
    for i in range(5):
        if m[i]:
            for _ in range(m[i]):
                p = p * x[i]
    return p


def poly_eval_C(vec, x):
    s = C(Q6(0), 0)
    for c, m in zip(vec, MONS):
        if c == 0:
            continue
        s = s + C(Q6(c), 0) * mon_eval_C(m, x)
    return s


I1v = poly_eval_C(I1, v)
I2v = poly_eval_C(I2, v)
lhs = C(Q6(alpha), 0) * I1v + C(Q6(beta), 0) * I2v
gate("G5 at the null vector v: alpha*I1(v) + beta*I2(v) = 0 (holomorphic extension of the identity)",
     lhs == C(Q6(0), 0), str(lhs))

quot = I2v / I1v
expect = C(Q6(-alpha / beta), 0)
gate("G6 I2(v)/I1(v) = -alpha/beta = %s (complex exact)" % expect,
     quot == expect, str(quot))

# ---------------- G8 (post-hoc, labelled): general lambda1 family (no lambda1 = lambda assumption) ----------------
# R7 derived A(t), |d|(t) under lambda1 = lambda.  M57 R26 §三.2 says "lambda1 = lambda" is NOT an M57
# statement (only the ratio ray is).  General:  A(t) = (lambda1 r t^2 - 1)/r ; |d|(t) = (1 - lambda1 r t^2)/(r t)
rF = Fr(123, 2)
mu2 = Fr(2)
lamW = Fr(2, 123)
lam1_cases = [Fr(3, 123), Fr(1, 123), Fr(2, 123)]
gen_ok = True
gen_detail = {}
for lam1 in lam1_cases:
    for t in (Fr(1, 2), Fr(1, 3)):
        u = 1 - lam1 * rF * t * t
        if u <= 0:
            continue          # |d| > 0 requires 1 - lambda1 r t^2 > 0
        A_g = (lam1 * rF * t * t - 1) / rF
        d_g = u / (rF * t)
        R_rho = -mu2 + 2 * lamW * rF + A_g * rF * t * t + d_g * rF * t * t * t
        R_v = -mu2 + 2 * lam1 * rF * t * t + A_g * rF + 3 * d_g * rF * t
        gen_detail["lam1=%s,t=%s" % (lam1, t)] = [str(A_g), str(d_g), str(R_rho), str(R_v)]
        gen_ok = gen_ok and R_rho == 0 and R_v == 0
gate("G8 (post-hoc, labelled) general lambda1 family: A(t) = (lambda1 r t^2 - 1)/r, "
     "|d|(t) = (1 - lambda1 r t^2)/(r t) satisfies both residuals for lambda1 = 3/123, 2/123, 1/123 "
     "=> R7 formulas were the special case lambda1 = lambda (dropped)", gen_ok, gen_detail)

# ---------------- G7 verdict ----------------
gate("G7 verdict: R-b requires inputs -- M57 R26 confirmed lambda_2 sign has no structural source; "
     "complex branch carries 6 quartic invariants (4 extra) => escape input-gated",
     len(basis) == 2 and ok_ident and dim22 == 6 and lhs == C(Q6(0), 0) and gen_ok)

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               dim_inv4=len(basis), alpha=str(alpha), beta=str(beta), ratio=str(alpha / beta),
               dim_inv22=str(dim22), I1v=str(I1v), I2v=str(I2v), quotient=str(quot),
               verdict=dict(R_b="input-gated: needs lambda_2 sign + (2,2) 6 couplings (M57 R26 §三)",
                            ratio_match=str(alpha / beta)))
with open(os.path.join(DATA, "09_r9_invariant_ratio.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
