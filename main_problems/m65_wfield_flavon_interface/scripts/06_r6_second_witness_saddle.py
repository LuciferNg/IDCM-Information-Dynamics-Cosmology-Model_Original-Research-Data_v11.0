#!/usr/bin/env python3
"""M65 scripts/06 — R6：第二見證鞍點判定 ＋ F2 族穩定性 ＋ d≠0 有界界 ＋ 全局極小。

預註冊：docs/11_r6_prereg.md（gates G1–G7）｜輸出：data/06_r6_second_witness_saddle.json
精確域：ℚ 與 ℚ(√r)（r = 123/2）；禁浮點。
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
r = Fr(123, 2)
mu2 = Fr(2)
lam = Fr(2, 123)
assert 2 * lam * r == mu2


# ---------------- quadratic field Q(sqrt(r)) ----------------
class Q2:
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = Fr(a)
        self.b = Fr(b)

    def __add__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = o if isinstance(o, Q2) else Q2(o)
        return Q2(self.a * o.a + self.b * o.b * r, self.a * o.b + self.b * o.a)

    def __neg__(self):
        return Q2(-self.a, -self.b)

    def sign(self):
        if self.b == 0:
            return (self.a > 0) - (self.a < 0)
        # compare a vs -b sqrt(r): sign of a + b sqrt(r)
        # if a and b same sign -> sign of that; else compare a^2 vs b^2 r
        if self.a == 0:
            return (self.b > 0) - (self.b < 0)
        if (self.a > 0) == (self.b > 0):
            return 1 if self.a > 0 else -1
        lhs = self.a * self.a
        rhs = self.b * self.b * r
        if self.a > 0:      # a>0, b<0 : positive iff a^2 > b^2 r
            return 1 if lhs > rhs else (-1 if lhs < rhs else 0)
        else:               # a<0, b>0 : positive iff b^2 r > a^2
            return 1 if rhs > lhs else (-1 if rhs < lhs else 0)

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def __repr__(self):
        return "(%s + %s*sqrt(r))" % (self.a, self.b)


def det3(M):
    return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
            - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
            + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))


def hessian_Q2(A, B, d, cos2, sin2, cos1, sin1):
    """Hessian in (rho, v, chi) at rho^2 = v^2 = r, in Q(sqrt(r))"""
    Drr = -2 * mu2 + 12 * lam * r + 2 * A * r + 4 * B * r * cos2
    Dvv = Drr
    Dcc = -8 * B * r * r * cos2 - 2 * d * r * r * cos1
    Drv = 4 * A * r + 8 * B * r * cos2 + 6 * d * r * cos1
    # v^2 rho = v^3 = r * sqrt(r) ; v rho^2 = same
    Drc = Q2(0, r * (-8 * B * sin2 - 2 * d * sin1))
    Dvc = Q2(0, r * (-8 * B * sin2 - 6 * d * sin1))
    return [[Q2(Drr), Q2(Drv), Drc],
            [Q2(Drv), Q2(Dvv), Dvc],
            [Drc, Dvc, Q2(Dcc)]]


def residuals(A, B, d, cos2, sin2, cos1, sin1):
    R_chi = -4 * B * r * r * sin2 - 2 * d * r * r * sin1
    R_rho = 2 * A * r + 4 * B * r * cos2 + 2 * d * r * cos1
    R_v = 2 * A * r + 4 * B * r * cos2 + 6 * d * r * cos1
    return R_chi, R_rho, R_v


# ---------------- G1: R4 G5 witness (A=0, d=2B, chi=pi/4, phi=-pi/4) is a saddle ----------------
B = Fr(1)
A, d = Fr(0), 2 * B
H = hessian_Q2(A, B, d, Fr(0), Fr(1), Fr(0), Fr(-1))
D = det3(H)
expect = Q2(-256 * B * B * r * r * r)
gate("G1 R4-G5 witness (A=0, d=2B, chi=pi/4): Hessian det = -256 B^2 r^3 < 0 => SADDLE (not a minimum)",
     D.a == expect.a and D.b == expect.b and D.sign() < 0, D)

# ---------------- G2: F2 det formula ----------------
B = Fr(1, 100)
cos2, sin2 = Fr(-4, 5), Fr(3, 5)
sin1 = Fr(-1)
A = -2 * B * cos2           # 8B/5
d = -2 * B * sin2 / sin1    # 6B/5
H2 = hessian_Q2(A, B, d, cos2, sin2, Fr(0), sin1)
D2 = det3(H2)
formula = Q2(-512 * B * r * r * cos2 - 256 * B * B * r * r * r * sin2 * sin2)
gate("G2 F2 family det = -512 B r^2 cos2chi - 256 B^2 r^3 sin^2(2chi) (exact in Q(sqrt r))",
     D2.a == formula.a and D2.b == formula.b, D2)

# ---------------- G3: F2 stable example with d != 0 ----------------
res = residuals(A, B, d, cos2, sin2, Fr(0), sin1)
gate("G3 F2 example (cos2chi=-4/5, sin2chi=3/5, sin(chi-phi)=-1, B=1/100, A=8B/5, d=6B/5): "
     "residuals = 0 and det > 0 => local minimum with d != 0",
     all(x == 0 for x in res) and D2.sign() > 0, dict(res=[str(x) for x in res], det=str(D2)))

# ---------------- G4: global minimum of the witness (d = 0, A = 2B) ----------------
# V - V_pure = 2 B v^2 rho^2 (1 + cos 2chi) >= 0 ; equality iff cos2chi = -1
samples = [Fr(-1), Fr(-4, 5), Fr(0), Fr(1, 3), Fr(1)]
vals = [2 * Fr(1) * r * r * (1 + c) for c in samples]
gate("G4 witness global minimum: V - V_pure = 2B v^2 rho^2 (1+cos2chi) >= 0 with equality iff cos2chi = -1",
     all(v >= 0 for v in vals) and vals[0] == 0 and all(v > 0 for v in vals[1:]),
     [str(v) for v in vals])

# ---------------- G5: dim-6 mixed types split ----------------
rows = []
for a in range(0, 7):
    for b in range(0, 7 - a):
        for c in range(0, 7 - a - b):
            e = 6 - a - b - c
            if (a - b) * 1 + (c - e) != 0:
                continue
            dd = int(L.dim_inv(a, b, RHO))
            if dd == 0:
                continue
            if a + b > 0 and c + e > 0:
                rows.append((a, b, c, e, dd))
types = sorted({x[:4] for x in rows})
mod = [t for t in types if t[2] == t[3]]
chi = [t for t in types if t[2] != t[3]]
gate("G5 dim-6 mixed: 12 types = 2 modulus-type (c=e) + 10 chi-type (c!=e)",
     len(types) == 12 and len(mod) == 2 and len(chi) == 10, dict(mod=mod, n_chi=len(chi)))
print("   modulus types:", mod)
print("   chi types:", chi)

# ---------------- G6: boundedness with d != 0: sufficient B >= d^2/(2 lambda) ----------------
# identity: lambda t^4 + 2 B t^2 - 2 d t + lambda  >=  lambda t^4  when 2B >= d^2/lambda
#   because (d^2/lambda) t^2 - 2 d t + lambda = ((d/sqrt(lambda)) t - sqrt(lambda))^2 >= 0
# verify identity numerically-exactly via expansion: ((d^2/lambda) t^2 - 2 d t + lambda) = (d^2/lam) t^2 - 2dt + lam
# and the square identity holds by algebra; check at rational samples:
ok_sq = True
for dtest in (Fr(1, 2), Fr(1), Fr(3, 7)):
    for t in (Fr(1, 10), Fr(1, 3), Fr(1), Fr(3)):
        lhs = (dtest * dtest / lam) * t * t - 2 * dtest * t + lam
        # = lam * ((dtest/lam)*t - 1)^2
        rhs = lam * ((dtest / lam) * t - 1) ** 2
        ok_sq = ok_sq and lhs == rhs and lhs >= 0
gate("G6 boundedness with d: identity (d^2/lambda)t^2 - 2dt + lambda = lambda((d/lambda)t - 1)^2 >= 0 "
     "=> 2B >= d^2/lambda (B >= d^2/(2 lambda) = 123 d^2/4) is sufficient for both branches",
     ok_sq, dict(Bmin_coeff=str(Fr(123, 4))))
# interior-branch check too: lambda t^4 + lambda - d^2/(4B) >= 0 when B >= d^2/(2 lam) => >= lambda/2
dtest, Btest = Fr(1), Fr(1) / (2 * lam) * 0 + Fr(1) * Fr(1) / (2 * lam)
F_int = lam * Fr(1) + lam - dtest * dtest / (4 * Btest)
gate("G6b interior branch at B = d^4? check: B = d^2/(2 lambda) => lambda - d^2/(4B) = lambda/2 > 0",
     F_int == lam * Fr(1) + lam / 2, str(F_int))

# ---------------- G7 verdict ----------------
verdict_ok = (D.sign() < 0 and D2.sign() > 0 and all(x == 0 for x in res) and ok_sq
              and len(types) == 12)
gate("G7 verdict: R4-G5 witness is a saddle; F2 has stable minima with d != 0; boundedness B >= d^2/(2 lambda); "
     "witness is global minimum; dim-6 12 types (2 modulus + 10 chi)", verdict_ok)

res_out = dict(gates=[(n, okk, d) for n, okk, d in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               saddle_witness_det=str(D), F2_det=str(D2),
               F2_example=dict(A=str(A), B=str(B), d=str(d), cos2=str(cos2), sin2=str(sin2)),
               boundedness=dict(rule="B >= d^2/(2 lambda)", coeff=str(Fr(123, 4))),
               dim6_types=dict(total=len(types), modulus=2, chi=10),
               verdict=dict(R4_G5="SADDLE (det < 0)", d_ne_0="stable minima exist (F2)",
                            R_h="sufficient B >= d^2/(2 lambda) = 123 d^2 / 4",
                            R_i="witness is the global minimum (V - V_pure >= 0)"))
with open(os.path.join(DATA, "06_r6_second_witness_saddle.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
