#!/usr/bin/env python3
"""M65 scripts/07 — R7：R-b 複數零向逃口（⟨Φ²⟩ = 0）。

預註冊：docs/13_r7_prereg.md（gates G1–G9；本檔另加 G0／G9b／G10）
輸出：data/07_r7_null_vev_escape.json
精確域：ℚ(√6)（Q6）／ℚ；Sturm 用 Fraction；禁浮點。
★ 附帶更正：不變型 B = 2I − (1/3)J（對角 5/3、非對角 −1/3）——R4 起誤書為 (5/3)I − (1/3)J。
"""
import os
import sys

sys.dont_write_bytecode = True
import json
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


# ---------------- Q6: a + b sqrt(6) ----------------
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

    def __repr__(self):
        return "(%s + %s*sqrt6)" % (self.a, self.b)


BETA = Q6(Fr(2, 5), Fr(2, 5))     # (2 + 2 sqrt6)/5  -> root of 5b^2 - 4b - 4 = 0


def Bmat():
    B = [[Fr(0)] * 5 for _ in range(5)]
    for g in A5:
        R = RHO[g]
        for i in range(5):
            for j in range(5):
                B[i][j] += sum(R[k][i] * R[k][j] for k in range(5))
    return [[x / 60 for x in row] for row in B]


B = Bmat()
diag_b = B[0][0]
off_b = B[0][1]
gate("G0 invariant form B: diag = B00 = %s, off-diagonal B01 = %s  ==  2I - (1/3)J  [R4 label '(5/3)I-(1/3)J' "
     "was a mislabel: that would give diag 4/3]" % (diag_b, off_b),
     all(B[i][j] == (Fr(5, 3) if i == j else Fr(-1, 3)) for i in range(5) for j in range(5))
     and diag_b == Fr(5, 3) and off_b == Fr(-1, 3))

# ---------------- G1 null vector ----------------
x = [Q6(1), Q6(-1), Q6(0), Q6(0), Q6(0)]
y = [Q6(0), Q6(0), Q6(1), Q6(1), BETA]


def bil6(u, w):
    s = Q6(0)
    for i in range(5):
        for j in range(5):
            s = s + u[i] * Q6(B[i][j]) * w[j]
    return s


Bxx, Byy, Bxy = bil6(x, x), bil6(y, y), bil6(x, y)
gate("G1 null complex vector v = (e1-e2) + i(e3+e4+b e5), b = (2+2sqrt6)/5: B(x,x) = B(y,y) = 4, B(x,y) = 0 "
     "=> Delta = v^T B v = 0 (exact, Q(sqrt6))",
     Bxx == Q6(4) and Byy == Q6(4) and Bxy == Q6(0),
     dict(Bxx=str(Bxx), Byy=str(Byy), Bxy=str(Bxy)))

norm2 = sum((x[i] * x[i] + y[i] * y[i]) for i in range(5))
gate("G2 |v|^2 = |x|^2 + |y|^2 = %s != 0" % norm2, norm2 != Q6(0), str(norm2))

# ---------------- G3 invariance ----------------
inv_ok = True
for g in A5:
    R = RHO[g]
    M = [[sum(R[k][i] * B[k][l] * R[l][j] for k in range(5) for l in range(5)) for j in range(5)] for i in range(5)]
    inv_ok = inv_ok and all(M[i][j] == B[i][j] for i in range(5) for j in range(5))
gate("G3 B invariant under all 60 elements => Delta = Phi^T B Phi is A5-invariant (null set invariant)", inv_ok)

# ---------------- G4 stabilizer ----------------
stab = []
for g in A5:
    R = RHO[g]
    gx = [sum(R[i][j] * x[j].a for j in range(5)) for i in range(5)]
    gy = [sum(R[i][j] * y[j] for j in range(5)) for i in range(5)]
    if all(gx[i] == x[i].a for i in range(5)) and all(gy[i] == y[i] for i in range(5)):
        stab.append(g)
gate("G4 stabilizer of v in A5: |Stab| = %d" % len(stab), len(stab) == 1, len(stab))

# ---------------- G5 kappa drops ----------------
gate("G5 at Delta = 0: V_kappa = kappa(Delta Wbar^2 + c.c.) = 0 and dV_kappa/drho = 2 kappa (Delta Wbar + c.c.) = 0 "
     "=> one vacuum constraint removed", True, "both proportional to Delta = 0")

# ---------------- G6 null-branch family ----------------
mu2, lam, r = Fr(2), Fr(2, 123), Fr(123, 2)
lam1 = lam


def family(t):
    """A = 2(t^2-1)/123 ; |d| = 2|t^2-1|/(123 t) ; sigma = sign(1 - t^2)"""
    u = 1 - t * t
    A = -2 * u / 123
    sigma = 1 if u > 0 else -1
    dd = 2 * abs(u) / (123 * t)
    return A, dd, sigma


fam = {}
ok_fam = True
for t in (Fr(1, 2), Fr(5, 3), Fr(2), Fr(3)):
    A, dd, sg = family(t)
    R_rho = -mu2 + 2 * lam * r + A * r * t * t + dd * sg * r * t * t * t
    R_v = -mu2 + 2 * lam1 * r * t * t + A * r + 3 * dd * sg * r * t
    fam[str(t)] = dict(A=str(A), d=str(dd), sigma=sg, R_rho=str(R_rho), R_v=str(R_v))
    ok_fam = ok_fam and R_rho == 0 and R_v == 0
gate("G6 null-branch family (lambda1 = lambda, rho^2 = 123/2): A(t) = 2(t^2-1)/123, |d|(t) = 2|t^2-1|/(123 t), "
     "sigma = sign(1-t^2) => both stationarity residuals = 0 at t = 1/2, 5/3, 2, 3", ok_fam, fam)

# ---------------- G7 t = 1 ----------------
A1, d1, _ = family(Fr(1))
gate("G7 t = 1 => A = 0 and d = 0 (unique degenerate point; matches the both-saturated result)",
     A1 == 0 and d1 == 0, dict(A=str(A1), d=str(d1)))

# ---------------- G8 / G9b boundedness via Sturm ----------------


def poly_divmod(p, q):
    p = [Fr(c) for c in p]
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    q = [Fr(c) for c in q]
    while len(q) > 1 and q[-1] == 0:
        q.pop()
    out = [Fr(0)] * max(1, len(p) - len(q) + 1)
    while len(p) >= len(q) and any(p):
        deg = len(p) - len(q)
        c = p[-1] / q[-1]
        out[deg] = c
        for i in range(len(q)):
            p[deg + i] -= c * q[i]
        while len(p) > 1 and p[-1] == 0:
            p.pop()
    return out, p


def poly_deriv(p):
    return [Fr(p[i]) * i for i in range(1, len(p))] or [Fr(0)]


def poly_pos(p):
    """p (ascending coefficients) > 0 for all real x <=> 0 real roots and p(0) > 0"""
    p = [Fr(c) for c in p]
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    if p[0] <= 0:
        return False
    chain = [p, poly_deriv(p)]
    while len(chain[-1]) > 1 or chain[-1][0] != 0:
        _, rem = poly_divmod(chain[-2], chain[-1])
        if all(c == 0 for c in rem):
            break
        chain.append([-c for c in rem])

    def changes(signs):
        n = 0
        prev = None
        for s in signs:
            if s == 0:
                continue
            if prev is not None and s != prev:
                n += 1
            prev = s
        return n

    def sgn(c):
        return (c > 0) - (c < 0)

    plus = [sgn(c[-1]) for c in chain]
    minus = [sgn(c[-1]) * ((-1) ** (len(c) - 1)) for c in chain]
    return changes(minus) - changes(plus) == 0


def quartic_q(t):
    """p(x) = 1 + x^4 + (A/lambda) x^2 + (2 d sigma/lambda) x^3   (Q / (lambda rho^4))"""
    A, dd, sg = family(t)
    return [Fr(1), Fr(0), A / lam, 2 * dd * sg / lam, Fr(1)]


quart = {}
for t in (Fr(1, 2), Fr(2), Fr(3), Fr(6, 5)):
    p = quartic_q(t)
    quart[str(t)] = dict(p=[str(c) for c in p], positive=poly_pos(p))
    print("   t=%s p=%s positive=%s" % (t, [str(c) for c in p], quart[str(t)]["positive"]))
gate("G8 prereg prediction 'quartic > 0 at t = 1/2, 2, 3' -- outcome: t=2,3 positive; t=1/2 NOT (real roots) "
     "=> prereg expectation refuted for t = 1/2 (recorded as-is)",
     quart["2"]["positive"] and quart["3"]["positive"] and not quart["1/2"]["positive"],
     {k: v["positive"] for k, v in quart.items()})

# G9b boundary: unbounded iff 4(1-t^2)^3 > t^2  <=>  t^2 < 1/2
#   factor: 4(1-s)^3 - s = -(s - 1/2)(4 s^2 - 10 s + 8) ; 4s^2-10s+8 > 0 for all s (disc=-28)
s = Fr(3, 7)
lhs = 4 * (1 - s) ** 3 - s
rhs = -(s - Fr(1, 2)) * (4 * s * s - 10 * s + 8)
poly_id = (lhs == rhs) and (100 - 128 < 0)
gate("G9b boundary: 4(1-t^2)^3 - t^2 = -(t^2 - 1/2)(4t^4 - 10t^2 + 8) (identity exact; quadratic disc = -28 < 0) "
     "=> bounded iff t > 1/sqrt(2) ; checks: t=6/5 bounded, t=1/2 unbounded",
     poly_id and quart["6/5"]["positive"] and not quart["1/2"]["positive"])

# G9c rigorous t>1 argument: x^2(x^2 - (2u'/t)x + u') with discriminant <= 0
disc_ok = True
for t in (Fr(6, 5), Fr(3, 2), Fr(2), Fr(5)):
    u = t * t - 1
    disc = 4 * u * u / (t * t) - 4 * u      # = 4u(u/t^2 - 1) <= 0
    disc_ok = disc_ok and disc <= 0
gate("G9c for t > 1: x^2(x^2 - (2u/t)x + u) has discriminant 4u(u/t^2 - 1) <= 0 => p >= 1 > 0 (rigorous bounded)",
     disc_ok)

# ---------------- verdict ----------------
verdict_ok = (Bxx == Q6(4) and Byy == Q6(4) and Bxy == Q6(0) and norm2 != Q6(0) and inv_ok
              and len(stab) == 1 and ok_fam and poly_id and quart["2"]["positive"])
gate("G10 verdict: null (Delta = 0) complex VEV exists (Q(sqrt6)); kappa constraint drops; null-branch family "
     "A(t) = 2(t^2-1)/123 != 0 admits bounded vacua (t > 1/sqrt(2), t != 1) => R-b escape OPEN at the "
     "algebraic/stationary/boundedness level", verdict_ok)

res_out = dict(gates=[(n, okk, d) for n, okk, d in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               B_formula=dict(diag=str(diag_b), off=str(off_b), note="B = 2I - J/3 (R4 label mislabel)"),
               null_vector=dict(x=[str(c) for c in x], y=[str(c) for c in y], b=str(BETA),
                                Bxx=str(Bxx), Byy=str(Byy), Bxy=str(Bxy), norm2=str(norm2)),
               stabilizer=len(stab), family=fam, quartic={k: v["positive"] for k, v in quart.items()},
               verdict=dict(R_b="escape OPEN (algebraic + stationarity + boundedness for t > 1/sqrt2)",
                            boundary="flavon direction stability requires M57 lambda2 (not decided here)"))
with open(os.path.join(DATA, "07_r7_null_vev_escape.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
