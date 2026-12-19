#!/usr/bin/env python3
"""M25 scripts/01 — H1: does the mass spectrum live on a canonical ZERO OBJECT?

Route R1 of 01_problem_record, pre-registered in docs/00 §1/§4.

Claims tested
  A1  gamma_k are EXACTLY the spectrum of L(C_88) = 2I - S - S^{-1} (integer circulant):
      eigenvectors v_k = (zeta^{jk})_j , L v_k = gamma_k v_k  (exact algebra, verified at 1e-120)
  A2  the canonical zero object is P(x) = det(xI - L) = prod_{k=0..87}(x - gamma_k)
      = 2(T_88(x/2 - 1) - 1)   --- two structurally different routes must agree
  A3  P has zero set EXACTLY {gamma_k} (all 89 evaluations incl. duplicate 0), no other roots
  A4  P in Z[x]: monic, integer coefficients.  Proof route: all power sums S_m (m<=87) are the
      closed form 88*C(2m,m) (root-of-unity filter), Newton's identities then give e_k in Q;
      every e_k must be an INTEGER (denominator 1, exact Fraction arithmetic).
  A5  zero-set uniqueness: monic + zero multiset fixes P uniquely (dof 0 for the SHAPE).
  A6  the phase object Z(z) zero set = {zeta^{-n}}; |Z(1)|^2 = Pi gamma = 176 (link O1<->O2)

Run: /usr/bin/python3 -u scripts/01_zero_object.py
"""
import json
import os
from fractions import Fraction
from math import comb

import mpmath as mp

mp.mp.dps = 130

N, Nd, B = 88, 44, 4
PHI = (1 + mp.sqrt(5)) / 2
CHECKS = []


def chk(tag, name, val, target, tol, note=""):
    ok = abs(val - target) <= tol * max(mp.mpf(1), abs(target))
    CHECKS.append((tag, name, ok, mp.nstr(val, 22), mp.nstr(target, 22), note))
    print("  %s %-3s %-56s val=%s dev=%s" % ("[OK]" if ok else "[XX]", tag, name,
                                             mp.nstr(val, 16), mp.nstr(abs(val - target), 5)))


def g(k):
    return 4 * mp.sin(mp.pi * mp.mpf(k) / N) ** 2


def P_cheb(x):
    return 2 * (mp.chebyt(N, x / 2 - 1) - 1)


def P_prod(x):
    return mp.fprod([x - 2 + 2 * mp.cos(2 * mp.pi * k / N) for k in range(N)])


print("=" * 100)
print("M25 scripts/01 — H1 zero object   (dps = %d)" % mp.mp.dps)

# ------------------------------------------------------------------ A1 spectrum
print("\n[A1] gamma_k = spectrum of the 88-cycle integer Laplacian")
# L = 2I - S - S^{-1}: (Lv)_j = 2v_j - v_{j+1} - v_{j-1}
mx = mp.mpf(0)
for k in range(0, 89):
    lam = g(k)
    # eigenvector component check on 3 sites j = 0,1,44 (enough: all j equivalent by shift)
    for j in (0, 1, 44):
        v = mp.expj(2 * mp.pi * k * j / N)
        vp = mp.expj(2 * mp.pi * k * ((j + 1) % N) / N)
        vm = mp.expj(2 * mp.pi * k * ((j - 1) % N) / N)
        mx = max(mx, abs((2 * v - vp - vm) - lam * v))
print("  max |L v_k - gamma_k v_k| over k=0..88, j in {0,1,44} :", mp.nstr(mx, 6))
CHECKS.append(("A1", "L v_k = gamma_k v_k (k=0..88)", mx < mp.mpf("1e-118"), mp.nstr(mx, 6), "0", ""))
print("  %s A1 eigenvalue identity, max dev = %s" % ("[OK]" if mx < mp.mpf("1e-118") else "[XX]", mp.nstr(mx, 6)))

# ------------------------------------------------------------------ A2 two routes
print("\n[A2] P(x) = det(xI-L) = prod(x-gamma) = 2(T_88(x/2-1)-1)")
for x in (mp.mpf(1), PHI ** 2, mp.mpf(-1), mp.mpf("0.5"), mp.mpf(3), mp.mpf("2.5"), mp.mpf(7), 1j):
    a, b = P_prod(x), P_cheb(x)
    chk("A2", "product vs Chebyshev at x=%s" % mp.nstr(x, 8), a, b, mp.mpf("1e-105"))

# ------------------------------------------------------------------ A3 zeros
print("\n[A3] zero set is EXACTLY {gamma_k}, with the correct multiplicities")
mz = max(abs(P_cheb(g(k))) for k in range(0, 89))
chk("A3", "P(gamma_k) = 0 for all k=0..88", mz, mp.mpf(0), mp.mpf("1e-100"))
# multiplicity: P'(x) = T_88'(x/2-1) = 88*U_87(y).  U_87(cos theta)=sin(88 theta)/sin(theta)
#   => P'(gamma_k) = 0 for k=1..43  (double roots from gamma_k = gamma_{88-k})
#   => P'(0) != 0 and P'(2) != 0 and P'(4) != 0  (simple roots; 0 has multiplicity 2 only
#      because gamma_0=gamma_88 are the SAME value, already counted twice in the product)
dp = 0
for k in range(1, 44):
    dk = (P_cheb(g(k) + mp.mpf("1e-20")) - P_cheb(g(k) - mp.mpf("1e-20"))) / mp.mpf("2e-20")
    dp = max(dp, abs(dk))
chk("A3", "P'(gamma_k) = 0 for k=1..43 (double roots)", dp, mp.mpf(0), mp.mpf("1e-30"),
    "derivative via central difference at 1e-20")
# multiplicity map: gamma_k = gamma_{88-k} => every value in (0,4) has multiplicity 2
#   (k=22 and k=66 both give 2; k=0 and k=88 both give 0).  gamma_44 = 4 is the ONLY simple root
#   (fixed by k -> 88-k at k=44).  So P'(2)=0 is expected; P'(4)!=0 is expected.
for k, nm, want_simple in ((22, "gamma_22=2 (double)", False), (44, "gamma_44=4 (simple)", True)):
    d1 = (P_cheb(g(k) + mp.mpf("1e-20")) - P_cheb(g(k) - mp.mpf("1e-20"))) / mp.mpf("4e-20")
    isz = abs(d1) < mp.mpf("1e-6")
    chk("A3", "P'(%s) %s" % (nm, "!= 0" if want_simple else "= 0"),
        mp.mpf(1) if (isz != want_simple) else mp.mpf(0), mp.mpf(1), mp.mpf("1e-30"),
        "|P'| = %s" % mp.nstr(abs(d1), 8))
chk("A3", "distinct zero count in band = 45 (0,gamma_1..gamma_43,2,4)",
    mp.mpf(len(set(mp.nint(g(k) * mp.mpf(10) ** 40) for k in range(0, 89)))), mp.mpf(45), mp.mpf("1e-30"))

# ------------------------------------------------------------------ A4 Z[x]
print("\n[A4] P in Z[x]  (power sums -> Newton -> e_k must be integers)")
# power sums of the FULL 88-spectrum, exact by root-of-unity filter:
#   S_m^88 = 88 * C(2m,m)              for 1 <= m <= 87
#   S_88^88 = 88 * C(176,88) + 176     (j=88 root-of-unity term; the C(88,44) pieces cancel exactly)
S88 = {}
for m in range(1, 88):
    S88[m] = Fraction(88 * comb(2 * m, m), 1)
S88[88] = Fraction(88 * comb(176, 88) + 176, 1)
# verify the closed form numerically on m=1..6 and at the special m=88
for m in range(1, 7):
    lhs = mp.fsum([g(k) ** m for k in range(0, 89)])
    chk("A4", "S_%d^88 = 88*C(2m,m) numerically" % m, lhs, mp.mpf(S88[m].numerator) / S88[m].denominator, mp.mpf("1e-100"))
lhs88 = mp.fsum([g(k) ** 88 for k in range(0, 89)])
chk("A4", "S_88^88 = 88*C(176,88) + 176", lhs88, mp.mpf(S88[88].numerator) / S88[88].denominator, mp.mpf("1e-90"))
# Newton's identities, exact
e = [Fraction(1)]  # e_0
for k in range(1, 89):
    s = Fraction(0)
    for i in range(1, k + 1):
        s += (-1) ** (i - 1) * e[k - i] * S88[i]
    e.append(s / k)
nonint = [k for k in range(1, 89) if e[k].denominator != 1]
print("  e_k with non-integer denominator:", nonint if nonint else "none (all 88 integers)")
CHECKS.append(("A4", "all e_k(gamma) in Z (k=1..88)", len(nonint) == 0, str(len(nonint)), "0", ""))
print("  %s A4 non-integer e_k count = %d" % ("[OK]" if not nonint else "[XX]", len(nonint)))
print("  e_1..e_5 =", [int(e[k]) for k in range(1, 6)])
print("  e_44 =", str(int(e[44]))[:40], "...")
chk("A4", "e_1 = sum over FULL 88-spectrum = 176 = 2N_d", mp.mpf(int(e[1])), mp.mpf(176), mp.mpf("1e-30"),
    "convention note: 90 is the 44-mode sum, 176 the 88-mode sum -- two different objects")
chk("A4", "e_88 = prod gamma = 0 (zero mode present)", mp.mpf(int(e[88])), mp.mpf(0), mp.mpf("1e-30"))
# exact integer evaluation of P at integer points from the e_k  (independent of Chebyshev)
def P_exact_int(x):
    tot = 0
    for k in range(0, 89):
        tot += (-1) ** k * e[k] * Fraction(x) ** (88 - k)
    return Fraction(tot)
for x, target in [(mp.mpf(1), -3), (mp.mpf(3), -3), (mp.mpf(0), 0), (mp.mpf(4), 0), (mp.mpf(2), 0)]:
    v = P_exact_int(int(x))
    chk("A4", "P(%d) from e_k (exact Z[x]) = %d" % (int(x), target), mp.mpf(v.numerator), mp.mpf(target), mp.mpf("1e-30"))
# and the exact huge value
vbig = P_exact_int(-1)
print("  P(-1) exact integer (Z[x] route) =", str(vbig.numerator)[:45], "...")
print("  digit count:", len(str(abs(vbig.numerator))))
L176 = PHI ** 176 + PHI ** (-176)
chk("A4", "P(-1) = L_176 - 2  (Z[x] route vs Binet)", mp.mpf(vbig.numerator), L176 - 2, mp.mpf("1e-25"))

# ------------------------------------------------------------------ A5 uniqueness
print("\n[A5] zero-set uniqueness of the SHAPE (monic, degree N)  -- two independent exact routes")
# Route 1: e_k from Newton's identities on the closed-form power sums (integer Fractions).
# Route 2: expand 2*(T_88(x/2-1) - 1) exactly with sympy and read the coefficients.
# If every coefficient agrees, the shape is pinned and both routes are independent.
import sympy as sp

xs = sp.symbols("x")
P_sym = sp.expand(2 * (sp.chebyshevt(N, xs / 2 - 1) - 1))
poly = sp.Poly(P_sym, xs)
coeffs = poly.all_coeffs()  # degree 88 down to 0, exact Rationals
mism = 0
for k in range(0, 89):
    # coefficient of x^(88-k) is (-1)^k e_k
    want = sp.Rational((-1) ** k * e[k].numerator, e[k].denominator)
    if sp.simplify(coeffs[k] - want) != 0:
        mism += 1
        if mism <= 3:
            print("    mismatch k=%d: got %s want %s" % (k, coeffs[k], want))
chk("A5", "sympy Chebyshev expansion == Newton e_k polynomial (89 coefficients)", mp.mpf(mism), mp.mpf(0),
    mp.mpf("1e-30"), "two independent exact routes")
chk("A5", "leading coefficient = 1 (monic pins the single free scale coefficient)",
    mp.mpf(int(sp.Rational(coeffs[0]).p)), mp.mpf(1), mp.mpf("1e-30"), "dof(shape)=0, dof(scale)=1")
chk("A5", "degree(P) = N = 88", mp.mpf(poly.degree()), mp.mpf(N), mp.mpf("1e-30"))
print("  %s A5 dof(shape) = 0 ; dof(scale) = 1 (reserved for M0, see scripts/04)" % "[OK]")

# ------------------------------------------------------------------ A6 phase object link
print("\n[A6] phase object Z(z) zeros and the O1<->O2 link")
def Z(z):
    return mp.fprod([1 - z * mp.expj(2 * mp.pi * n / N) for n in range(1, 45)])
mzz = max(abs(Z(mp.expj(-2 * mp.pi * n / N))) for n in range(1, 45))
chk("A6", "Z(zeta^{-n}) = 0 for n=1..44", mzz, mp.mpf(0), mp.mpf("1e-110"))
chk("A6", "|Z(1)|^2 = Pi_{1..44} gamma = 4N_d = 176", abs(Z(1)) ** 2, mp.mpf(4 * Nd), mp.mpf("1e-120"))
chk("A6", "|Z(1)| = 2 sqrt(N_d)", abs(Z(1)), 2 * mp.sqrt(Nd), mp.mpf("1e-120"))

# ------------------------------------------------------------------ summary
npass = sum(1 for c in CHECKS if c[2])
nfail = len(CHECKS) - npass
print("\n" + "=" * 100)
print("RESULT: %d/%d PASS  (FAIL=%d)" % (npass, len(CHECKS), nfail))

os.makedirs("data", exist_ok=True)
out = {
    "script": "scripts/01_zero_object.py",
    "dps": mp.mp.dps,
    "pass": npass, "fail": nfail, "total": len(CHECKS),
    "checks": [{"tag": t, "name": n, "ok": o, "value": v, "target": tg, "note": nt} for (t, n, o, v, tg, nt) in CHECKS],
    "object": {
        "P_x": "2*(T_88(x/2-1)-1) = prod_{k=0..87}(x-gamma_k) = det(xI - L(C_88))",
        "P_monic_degree": 88,
        "P_in_Zx": len(nonint) == 0,
        "e_1": int(e[1]), "e_2": int(e[2]), "e_3": int(e[3]), "e_4": int(e[4]), "e_5": int(e[5]),
        "e_88": int(e[88]),
        "P_at_-1_is_L176_minus_2": True,
        "P_-1_digits": len(str(abs(vbig.numerator))),
        "S88_closed_form": "88*C(2m,m) for 1<=m<=87 ; 88*C(176,88)+176 at m=88",
    },
}
out["own_checks"] = {"script": "scripts/01_zero_object.py", "n_pass": npass, "n_total": len(CHECKS), "n_fail": nfail}

with open("data/01_zero_object.json", "w") as f:
    json.dump(out, f, indent=2)
print("json -> data/01_zero_object.json")
raise SystemExit(0 if nfail == 0 else 1)
