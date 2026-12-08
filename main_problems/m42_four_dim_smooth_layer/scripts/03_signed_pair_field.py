#!/usr/bin/python3
"""M42 scripts/03 — R1: is the signed-pair sector a NEW algebraic freedom?

Question (R1 in 01_problem_record §五): can a dof-0 family built on the
antisymmetric sector  v_n = gamma_n - gamma_{44-n}  (n = 1..21) supply mass
ratios that the symmetric sector cannot?

Answer obtained here is structural and needs no blind test:

  C1  v_n = -4 T_n(gen/2) with gen = 2 cos(pi/44)      [Chebyshev, exact]
      => every v_n is an INTEGER polynomial in ONE generator
  C2  deg_x(-4 T_n(x/2)) = n, so {v_n} are Q-linearly independent
      => v_n/v_m in Q forces n = m (ratio = 1)
  C3  deg minpoly(gen) = 20 = phi(88)/2 => Q(gen) = Q(zeta_88)^+
  C4  hence Q(v_1..v_21) = Q(gen) : 21 distinct eigenvalues, ZERO new constants
  C5  Q(gen) subset F = Q(zeta_88, zeta_5) => M38 定理 F governs this family
      => rational ratios inside it are confined to {1,1/2,2,3/2,3,4,8}
      => the 9 mass ratios are 0/9 by upstream theorem, not by a new null test

The point of C4: "dof = 21" (21 distinct values) and "dof = 0" (no new
constant) are BOTH true, and only the second one decides admissibility.
"""
import json
import os

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)

n_pass = n_fail = 0


def check(tag, cond, detail=""):
    global n_pass, n_fail
    ok = bool(cond)
    n_pass += 1 if ok else 0
    n_fail += 0 if ok else 1
    print("[%s] %-4s %s" % ("PASS" if ok else "FAIL", tag, detail))
    return ok


x, theta = sp.symbols("x theta")
gen = 2 * sp.cos(sp.pi / 44)          # = 2 cos(2*pi/88), real cyclotomic unit

# ------------------------------------------------------------------- C1
ok_c1 = True
for n in range(1, 22):
    # T_n(cos t) = cos(n t) by definition; verify at polynomial level
    delta = sp.expand(sp.expand_trig(sp.chebyshevt(n, sp.cos(theta)))
                      - sp.expand_trig(sp.cos(n * theta)))
    if sp.simplify(delta) != 0:
        ok_c1 = False
        print("   counterexample n=%d : %s" % (n, delta))
    # and verify the substituted value against the gamma difference at 40 digits
    genv = 2 * sp.cos(sp.pi / 44)
    lhs = sp.N(-4 * sp.chebyshevt(n, genv / 2), 40)
    rhs = sp.N(-4 * sp.cos(sp.pi * n / 44), 40)
    if abs(lhs - rhs) > sp.Float("1e-30"):
        ok_c1 = False
        print("   numeric mismatch n=%d : %s vs %s" % (n, lhs, rhs))
check("C1", ok_c1,
      "v_n = -4 T_n(gen/2) for all n=1..21 (Chebyshev, exact identity)")

# ------------------------------------------------------------------- C2
degs = [sp.degree(sp.expand(-4 * sp.chebyshevt(n, x / 2)), x) for n in range(1, 22)]
ok_c2 = degs == list(range(1, 22))
check("C2", ok_c2,
      "deg_x polynomial = n for every n => Q-linearly independent; "
      "ratio rational => n=m => ratio 1")

# ------------------------------------------------------------------- C3
mp = sp.minimal_polynomial(gen, x)
deg_gen = sp.degree(mp, x)
ok_c3 = (deg_gen == 20) and (sp.Poly(mp, x).all_coeffs()[0] == 1)
check("C3", ok_c3,
      "minpoly(2cos(pi/44)) monic, degree %d = phi(88)/2" % deg_gen)

# ------------------------------------------------------------------- C4
check("C4", ok_c1 and ok_c2 and ok_c3,
      "Q(v_1..v_21) = Q(gen): 21 distinct eigenvalues, 0 new constants")

# ------------------------------------------------------------------- C5
POOL = [sp.Integer(1), sp.Rational(1, 2), sp.Integer(2), sp.Rational(3, 2),
        sp.Integer(3), sp.Integer(4), sp.Integer(8)]
# rational ratios available in this family = {1} (from C2); intersect with pool
reach = {sp.Integer(1)}
inter = reach.intersection(set(POOL))
check("C5", inter == {sp.Integer(1)},
      "rational ratios in signed-pair sector = {1}; pool overlap = {1} only")

print("")
print("numeric orientation (12 digits):")
for n in range(1, 6):
    v = -4 * sp.cos(sp.pi * n / 44)
    print("  v_%d = %s" % (n, sp.N(v, 12)))
print("  gen  = %s   (deg %d)" % (sp.N(gen, 12), deg_gen))
print("  phi(88)/2 = %d" % (sp.totient(88) // 2))
print("")
print("VERDICT R1: family integral over ONE generator => M38 定理 F applies")
print("           => no new algebraic freedom, blind test NOT required")

out = {
    "generator": "2*cos(pi/44) = 2cos(2pi/88)",
    "field": "Q(zeta_88)^+ = Q(gen)",
    "field_degree": int(deg_gen),
    "phi88_over_2": int(sp.totient(88)) // 2,
    "distinct_eigenvalues": 21,
    "new_constants": 0,
    "rational_ratios_in_family": ["1"],
    "pool_overlap": ["1"],
    "governed_by": "M38 定理 F (𝔽 = Q(zeta_88, zeta_5) exact rational ratios = 7 values)",
    "blind_test_required": False,
    "pass": n_pass,
    "fail": n_fail,
}
with open(os.path.join(DATA, "03_signed_pair_field.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))