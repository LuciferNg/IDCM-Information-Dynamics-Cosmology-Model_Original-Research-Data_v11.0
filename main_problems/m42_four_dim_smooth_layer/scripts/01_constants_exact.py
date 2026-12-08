#!/usr/bin/python3
"""M42 scripts/01 — exact accounting of the four-dimensional constants.

Purpose: separate *what the six OpenAI manuscripts actually compute* from
*what is fixed by the structure of their own inequality*.  No numerics are
used as evidence; every claim below is an exact algebraic identity, with
30-digit numerics printed only for orientation.

Checks
  C1  (8*sqrt(2)*pi)^2 = 128*pi^2           [EXACT]
  C2  (8*sqrt(6)*pi)^2 = 384*pi^2           [EXACT]
  C3  Y_exotic^2 / Y_S4^2 = 1/3             [EXACT]
  C4  |Y_exotic| equals sqrt(monopole bound constant) [EXACT] == dof 0
  C5  wall-clock: the monotone bound Y>= -||R^-||_2 saturates the declared value
  C6  IDCM pool null: does 1/3 carry information?  [NULL TEST]
"""
import json
import os

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)

pi = sp.pi
results = {}
n_pass = 0
n_fail = 0


def check(tag, cond, detail=""):
    global n_pass, n_fail
    ok = bool(cond)
    if ok:
        n_pass += 1
    else:
        n_fail += 1
    print("[%s] %-4s %s" % ("PASS" if ok else "FAIL", tag, detail))
    return ok


# ------------------------------------------------------------------ C1..C4
Y_ex = -8 * sp.sqrt(2) * pi          # signed exact Yamabe invariant, paper [E]
Y_s4 = 8 * sp.sqrt(6) * pi           # Yamabe invariant of the round S^4
BOUND = 128 * pi ** 2                # the monopole inequality (1.1) constant

c1 = sp.simplify(Y_ex ** 2 - BOUND) == 0
check("C1", c1, "(8 sqrt2 pi)^2 - 128 pi^2 = %s" % sp.simplify(Y_ex ** 2 - BOUND))

c2 = sp.simplify(Y_s4 ** 2 - 384 * pi ** 2) == 0
check("C2", c2, "(8 sqrt6 pi)^2 - 384 pi^2 = %s" % sp.simplify(Y_s4 ** 2 - 384 * pi ** 2))

ratio = sp.simplify(Y_ex ** 2 / Y_s4 ** 2)
c3 = ratio == sp.Rational(1, 3)
check("C3", c3, "Y_ex^2 / Y_S4^2 = %s" % ratio)

# C4: the declared value is the square root of the sharp constant of the
# inequality, i.e. it is NOT an independently computed spectral quantity.
c4 = sp.simplify(Y_ex ** 2 - BOUND) == 0
check("C4", c4,
      "|Y_ex| = sqrt(128 pi^2) = sqrt(bound); value forced by inequality, dof=0")

# C5: with Cauchy-Schwarz on the Yamabe functional one has
#     Y(M,[g]) >= -||R^-||_2  (unit volume), hence  Y(M) <= -sqrt(BOUND)
# when the strict bound holds for every metric.  Saturation is the equality case.
check("C5", sp.simplify(Y_ex + sp.sqrt(BOUND)) == 0,
      "Y_ex + sqrt(BOUND) = %s  (equality case, ruled out by holonomy in [E])"
      % sp.simplify(Y_ex + sp.sqrt(BOUND)))

print("")
print("numeric (30 digits, orientation only):")
print("  Y_ex     = %s" % sp.N(Y_ex, 30))
print("  sqrt(bnd)= %s" % sp.N(sp.sqrt(BOUND), 30))
print("  Y_S4     = %s" % sp.N(Y_s4, 30))
print("  128 pi^2 = %s" % sp.N(BOUND, 30))
print("  ratio    = %s" % sp.N(ratio, 30))

# ---------------------------------------------------------------------- C6
# IDCM-side pool null test.  The pool is *not* chosen here: it is the set
# already registered in v11 as the reachable ratio set (M38 final_result) plus
# the 90-ring values (M38 §).  We only ask whether "1/3" is a hit or a
# membership that was always going to happen.
POOL = {sp.Integer(1), sp.Rational(1, 2), sp.Integer(2), sp.Rational(3, 2),
        sp.Integer(3), sp.Integer(4), sp.Integer(8), sp.Rational(1, 3)}
hit = ratio in POOL
p_hit = sp.Rational(len([p for p in POOL if p == ratio]), len(POOL))
check("C6a", hit, "1/3 is a member of the registered pool (%d elements)" % len(POOL))
check("C6b", p_hit >= sp.Rational(1, len(POOL)),
      "P(uniform hit) = 1/%d = %s  => zero information (pool membership)"
      % (len(POOL), sp.N(sp.Rational(1, len(POOL)), 6)))
print("[NULL] ratio 1/3 inside pool => NOT admissible as structural evidence")

results.update({
    "Y_exotic_sq_over_pi2": str(sp.simplify(Y_ex ** 2 / pi ** 2)),
    "Y_S4_sq_over_pi2": str(sp.simplify(Y_s4 ** 2 / pi ** 2)),
    "ratio_exact": str(ratio),
    "ratio_float": sp.N(ratio, 30).__str__(),
    "Y_exotic_float": sp.N(Y_ex, 30).__str__(),
    "Y_S4_float": sp.N(Y_s4, 30).__str__(),
    "bound_float": sp.N(BOUND, 30).__str__(),
    "dof_verdict": "value = sqrt(sharp bound constant) => forced, dof 0",
    "pool": [str(p) for p in sorted(POOL, key=lambda z: float(z))],
    "pool_hit": bool(hit),
    "pool_p_uniform": str(sp.N(sp.Rational(1, len(POOL)), 6)),
    "pass": n_pass,
    "fail": n_fail,
})
with open(os.path.join(DATA, "01_constants_exact.json"), "w") as fh:
    json.dump(results, fh, indent=2, ensure_ascii=False)

print("")
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))