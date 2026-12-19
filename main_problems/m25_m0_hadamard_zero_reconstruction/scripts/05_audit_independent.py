#!/usr/bin/env python3
"""M25 scripts/05 — INDEPENDENT AUDIT (dual-path rule).

Imports NOTHING from scripts/00..04.  Every number is reached by a structurally DIFFERENT route:

  Route pairs stated explicitly
  ------------------------------------------------------------------------------------------
  audited result              | this audit's independent route
  ------------------------------------------------------------------------------------------
  P(x) = 2(T_88(x/2-1)-1)     | explicit 88x88 INTEGER Laplacian matrix; det(xI - L) by exact
                              | Fraction Gaussian elimination (no Chebyshev, no gamma formula)
  moment ladder S_m closed    | numeric diagonalisation of the same matrix (numpy eigvalsh) and
                              | summation of lambda^m -- no root-of-unity filter, no closed form
  Pi_{1..43} gamma = N_d      | the SINE product identity Pi_{n=1..N-1} sin(pi n/N) = N/2^{N-1}
                              | (a different classical identity), giving 4^43*(sqrt(88/2^87))^2
  forced-point identity       | PRODUCT form Pi(x-gamma_k) evaluated at x = 2+2cos(r pi),
                              | compared against the Chebyshev-side value 2(cos(88 r pi)-1)
  ------------------------------------------------------------------------------------------

Run: /usr/bin/python3 -u scripts/05_audit_independent.py
"""
import json
import os
from fractions import Fraction

import mpmath as mp
import numpy as np

mp.mp.dps = 60
N, Nd, B = 88, 44, 4
PHI = (1 + mp.sqrt(5)) / 2
CHECKS = []


def chk(tag, name, val, target, tol):
    ok = abs(val - target) <= tol * max(mp.mpf(1), abs(target))
    CHECKS.append((tag, name, ok, mp.nstr(val, 22), mp.nstr(target, 22)))
    print("  %s %-3s %-58s val=%s dev=%s" % ("[OK]" if ok else "[XX]", tag, name,
                                             mp.nstr(val, 16), mp.nstr(abs(val - target), 5)))


# ---------------------------------------------------------------- E1 explicit Laplacian
print("=" * 100)
print("M25 scripts/05 — independent audit   (dps = %d)" % mp.mp.dps)
print("\n[E1] explicit 88x88 integer Laplacian; det(xI - L) by exact Fraction elimination")

n = N
L = [[0] * n for _ in range(n)]
for i in range(n):
    L[i][i] = 2
    L[i][(i + 1) % n] -= 1
    L[i][(i - 1) % n] -= 1
# sanity: rows sum to 0 (Laplacian property)
rowsums = [sum(row) for row in L]
print("  max |row sum| =", max(abs(r) for r in rowsums), "(Laplacian => 0)")
CHECKS.append(("E1", "L is a Laplacian (every row sums to 0)", 1 if max(abs(r) for r in rowsums) == 0 else 0,
               max(abs(r) for r in rowsums), 0))


def det_int(A):
    """exact integer determinant (Bareiss fraction-free elimination)"""
    M = [row[:] for row in A]
    m = len(M)
    sign = 1
    prev = 1
    for k in range(m - 1):
        if M[k][k] == 0:
            sw = None
            for i in range(k + 1, m):
                if M[i][k] != 0:
                    sw = i
                    break
            if sw is None:
                return 0
            M[k], M[sw] = M[sw], M[k]
            sign = -sign
        for i in range(k + 1, m):
            mik = M[i][k]
            for j in range(k + 1, m):
                M[i][j] = (M[i][j] * M[k][k] - mik * M[k][j]) // prev
        prev = M[k][k]
        for i in range(k + 1, m):
            M[i][k] = 0
    return sign * M[m - 1][m - 1]


def charpoly_at(x):
    """det(xI - L) for integer x -> exact Python int"""
    A = [[(x if i == j else 0) - L[i][j] for j in range(n)] for i in range(n)]
    return det_int(A)


L176 = PHI ** 176 + PHI ** (-176)
targets = {0: Fraction(0), 1: Fraction(-3), 2: Fraction(0), 3: Fraction(-3), 4: Fraction(0)}
det_table = {}
for x, want in targets.items():
    d = charpoly_at(x)
    det_table[x] = d
    chk("E1", "exact det(%d*I - L) = %s" % (x, want), mp.mpf(d.numerator) / d.denominator,
        mp.mpf(want.numerator) / want.denominator, mp.mpf("1e-40"))
# the big one: det(-I - L) and det(5I - L) must be the INTEGER L_176 - 2
for x in (-1, 5):
    d = charpoly_at(x)
    det_table[x] = d
    print("  det(%d*I - L) = %s  (%d digits, integer: %s)" % (x, str(d.numerator)[:35], len(str(abs(d.numerator))),
                                                            d.denominator == 1))
    chk("E1", "exact det(%d*I - L) = L_176 - 2" % x, mp.mpf(d.numerator), L176 - 2, mp.mpf("1e-25"))
    CHECKS.append(("E1", "det(%d*I - L) is an integer (Z[x] confirmation)" % x, 1 if d.denominator == 1 else 0, 1, 1))
# and the same value at both signs (T_88 even)
chk("E1", "P(-1) = P(5) (evenness of T_88 in y)", mp.mpf(det_table[-1].numerator), mp.mpf(det_table[5].numerator),
    mp.mpf("1e-30"))

# ---------------------------------------------------------------- E2 numeric diagonalisation
print("\n[E2] numeric diagonalisation (numpy eigvalsh) -> power sums, no closed form used")
A = np.array(L, dtype=float)
ev = np.linalg.eigvalsh(A)
print("  eigenvalue count = %d ; min = %.12f ; max = %.12f" % (len(ev), ev.min(), ev.max()))
CHECKS.append(("E2", "numeric spectrum min = 0", 1 if abs(ev.min()) < 1e-10 else 0, ev.min(), 0.0))
CHECKS.append(("E2", "numeric spectrum max = B = 4", 1 if abs(ev.max() - 4.0) < 1e-10 else 0, ev.max(), 4.0))
for m in range(1, 7):
    num = float(np.sum(ev ** m))
    # CONVENTION (audit-side, pitfall 53): the 88x88 matrix has the FULL 88-spectrum,
    # so the correct closed form here is 88*C(2m,m) (NOT the 44-mode 4^m/2 + N_d*C(2m,m)).
    cf = 88 * __import__("math").comb(2 * m, m)
    chk("E2", "numeric sum over 88 eigenvalues lambda^%d = 88*C(2m,m) = %d" % (m, cf),
        mp.mpf(num), mp.mpf(cf), mp.mpf("1e-9"))
# the 44-mode ladder is the half of the 88-spectrum; the eigenvalue route reaches the same
# integers without ever writing gamma_n = 4 sin^2(pi n/88)
print("  (numeric route reaches the same integers to float64 precision 1e-9)")

# ---------------------------------------------------------------- E3 sine product
print("\n[E3] Pi_{1..43} gamma = N_d via the SINE product identity (different classical identity)")
sinprod = mp.fprod([mp.sin(mp.pi * mp.mpf(k) / N) for k in range(1, 44)])
pred = mp.sqrt(mp.mpf(N) / mp.mpf(2) ** (N - 1))
chk("E3", "Pi_{1..43} sin(pi k/88) = sqrt(88/2^87)", sinprod, pred, mp.mpf("1e-40"))
chk("E3", "4^43 * (Pi sin)^2 = N_d = 44", mp.mpf(4) ** 43 * sinprod ** 2, mp.mpf(Nd), mp.mpf("1e-40"))
# cross-check the classical identity itself at small N (independent verification of the tool)
for NN in (3, 4, 5, 7, 11):
    lhs = mp.fprod([mp.sin(mp.pi * mp.mpf(k) / NN) for k in range(1, NN)])
    chk("E3", "classical identity at N=%d" % NN, lhs, mp.mpf(NN) / mp.mpf(2) ** (NN - 1), mp.mpf("1e-40"))

# ---------------------------------------------------------------- E4 product form at forced points
print("\n[E4] forced-point identity via the PRODUCT form (not Chebyshev)")
for rn, rd in [(1, 8), (1, 5), (2, 5), (1, 3), (1, 2), (1, 7), (3, 10)]:
    rp = mp.pi * mp.mpf(rn) / rd
    x = 2 + 2 * mp.cos(rp)
    prodv = mp.fprod([x - 2 + 2 * mp.cos(2 * mp.pi * k / N) for k in range(N)])
    chebv = 2 * (mp.cos(88 * rp) - 1)
    chk("E4", "product form = 2(cos(88 r pi)-1) at r=%d/%d" % (rn, rd), prodv, chebv, mp.mpf("1e-40"))

# ---------------------------------------------------------------- E5 doc/data consistency
print("\n[E5] data artefacts present and self-consistent")
for fn in ("data/00_reproduction_gate.json", "data/01_zero_object.json", "data/02_moment_ladder.json",
           "data/03_forced_points.json", "data/04_scale_theorem.json"):
    ok = os.path.exists(fn)
    j = json.load(open(fn)) if ok else {}
    consistent = ok and j.get("fail") == 0
    CHECKS.append(("E5", "%s exists with fail=0" % fn, 1 if consistent else 0, 1, 1))
    print("  %s %s  pass=%s fail=%s" % ("[OK]" if consistent else "[XX]", fn, j.get("pass"), j.get("fail")))

# ---------------------------------------------------------------- summary
npass = sum(1 for c in CHECKS if c[2])
nfail = len(CHECKS) - npass
print("\n" + "=" * 100)
print("RESULT: %d/%d PASS  (FAIL=%d)" % (npass, len(CHECKS), nfail))

os.makedirs("data", exist_ok=True)
out = {
    "script": "scripts/05_audit_independent.py",
    "route_pairs": {
        "P(x)": "explicit integer Laplacian determinant vs Chebyshev closed form",
        "moment ladder": "numeric diagonalisation vs root-of-unity closed form",
        "zero product": "sine product identity vs gamma product",
        "forced points": "product form vs Chebyshev form",
    },
    "pass": npass, "fail": nfail, "total": len(CHECKS),
    "checks": [{"tag": t, "name": nm, "ok": o, "value": v, "target": tg} for (t, nm, o, v, tg) in CHECKS],
    "det_table": {str(k): str(v.numerator) if v.denominator == 1 else str(v) for k, v in det_table.items()},
}
out["own_checks"] = {"script": "scripts/05_audit_independent.py", "n_pass": npass, "n_total": len(CHECKS), "n_fail": nfail}

with open("data/05_audit_independent.json", "w") as f:
    json.dump(out, f, indent=2)
print("json -> data/05_audit_independent.json")
raise SystemExit(0 if nfail == 0 else 1)
