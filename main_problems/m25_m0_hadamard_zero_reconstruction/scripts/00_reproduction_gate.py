#!/usr/bin/env python3
"""M25 scripts/00 — 重現閘 (reproduction gate).

Reproduces every PREDECESSOR fact this record relies on, from first definitions only.
Imports nothing from other IDCM scripts (independence requirement).

Predecessor facts reproduced
  P1  gamma_k = 4 sin^2(pi k/88) = 2 - 2cos(2 pi k/88) = |1-zeta^k|^2        (definition, exact)
  P2  gamma_22 = 2 exactly, gamma_44 = 4, gamma_0 = gamma_88 = 0, symmetry
  P3  sum_{n=1..44} gamma_n = 90 = B(N_d+1)/2          [O211]
  P4  moment ladder m=2,3: 272, 912  (previously recorded values)          [O211/M21]
  P5  Pi_{1..43} gamma = N_d = 44 ; Pi_{1..44} gamma = 4N_d = 176 ; Pi_{1..87} gamma = N^2
  P6  |Z(1)|^2 = 176 ; |Z(1)| = 2 sqrt(N_d)                                 [M25 record diagnostic]
  P7  |Z(1/phi)|^2 = phi^3 - phi^-85 ; |Z(phi)|^2 = phi^91 - phi^3 ;
      |Z(-phi)|^2 = phi^85 - phi^-3                                        [M25 record diagnostic]
  P8  Pi_{n!=22, 1..44}(1 - gamma_n/2) = N_d/2^43                           [M8 docs/09]
  P9  Pi_{n=1..43} cos(pi n/88) = sqrt(N_d)/2^43                            [M8 docs/09]
  P10 Chebyshev product identity  Pi_{k=0..N-1}(u - 2cos(2 pi k/N)) = 2(T_N(u/2) - 1)
      checked at N = 2,3,4,88 (independent small-N exact checks before using N=88)
  P11 target dex values (definition sanity, not a claim)

Run: /usr/bin/python3 -u scripts/00_reproduction_gate.py
"""
import json
import os
from math import comb

import mpmath as mp

mp.mp.dps = 150

N, Nd, B = 88, 44, 4
PHI = (1 + mp.sqrt(5)) / 2

CHECKS = []


def chk(tag, name, val, target, tol, note=""):
    """tolerance-form check (never '=='; see mpmath-verification pitfalls 3/16)."""
    ok = abs(val - target) <= tol * max(mp.mpf(1), abs(target))
    CHECKS.append((tag, name, ok, mp.nstr(val, 20), mp.nstr(target, 20), note))
    flag = "[OK]" if ok else "[XX]"
    print("  %s %-4s %-52s val=%s dev=%s" % (flag, tag, name, mp.nstr(val, 16), mp.nstr(abs(val - target), 5)))


def g(n):
    return 4 * mp.sin(mp.pi * mp.mpf(n) / N) ** 2


print("=" * 100)
print("M25 scripts/00 — reproduction gate   (dps = %d)" % mp.mp.dps)

# ---------------------------------------------------------------- P1
print("\n[P1] definition: 4sin^2(pi k/88) = 2 - 2cos(2pi k/88) = |1-zeta^k|^2")
mx = mp.mpf(0)
for k in range(0, 89):
    z = mp.expj(2 * mp.pi * k / N)
    a = 4 * mp.sin(mp.pi * mp.mpf(k) / N) ** 2
    b = 2 - 2 * mp.cos(2 * mp.pi * mp.mpf(k) / N)
    c = abs(1 - z) ** 2
    mx = max(mx, abs(a - b), abs(a - c))
print("  max deviation over k=0..88 :", mp.nstr(mx, 5))
CHECKS.append(("P1", "definition three-form agreement k=0..88", mx < mp.mpf("1e-120"), mp.nstr(mx, 5), "0", ""))
print("  %s P1 three-form max dev = %s" % ("[OK]" if mx < mp.mpf("1e-120") else "[XX]", mp.nstr(mx, 5)))

# ---------------------------------------------------------------- P2
print("\n[P2] landmark values / symmetry")
chk("P2", "gamma_22 = 2 (exact centre)", g(22), mp.mpf(2), mp.mpf("1e-120"))
chk("P2", "gamma_44 = 4 (band top = B)", g(44), mp.mpf(4), mp.mpf("1e-120"))
chk("P2", "gamma_0 = 0", g(0), mp.mpf(0), mp.mpf("1e-120"))
smax = max(abs(g(k) - g(88 - k)) for k in range(1, 45))
chk("P2", "symmetry gamma_k = gamma_{88-k}", smax, mp.mpf(0), mp.mpf("1e-120"))

# ---------------------------------------------------------------- P3 / P4
print("\n[P3/P4] moment ladder (recorded values)")
S = {m: mp.fsum([g(n) ** m for n in range(1, 45)]) for m in range(1, 6)}
for m, rec in [(1, 90), (2, 272), (3, 912), (4, 3208), (5, 11600)]:
    chk("P3" if m <= 3 else "P4", "sum_{n=1..44} gamma_n^%d = %d" % (m, rec), S[m], mp.mpf(rec), mp.mpf("1e-40"))
# O211 structural form for m=1
chk("P3", "90 = B(N_d+1)/2", S[1], mp.mpf(B) * (Nd + 1) / 2, mp.mpf("1e-40"))

# ---------------------------------------------------------------- P5
print("\n[P5] zero products")
p43 = mp.fprod([g(n) for n in range(1, 44)])
p44 = p43 * g(44)
p87 = mp.fprod([g(n) for n in range(1, 88)])
chk("P5", "Pi_{n=1..43} gamma_n = N_d = 44", p43, mp.mpf(Nd), mp.mpf("1e-40"))
chk("P5", "Pi_{n=1..44} gamma_n = 4N_d = 176", p44, mp.mpf(4 * Nd), mp.mpf("1e-40"))
chk("P5", "Pi_{n=1..87} gamma_n = N^2 = 7744", p87, mp.mpf(N) ** 2, mp.mpf("1e-40"))

# ---------------------------------------------------------------- P6/P7
print("\n[P6/P7] phase object Z(z) = Pi_{n=1..44}(1 - z zeta^n)")


def Z(z):
    return mp.fprod([1 - z * mp.expj(2 * mp.pi * n / N) for n in range(1, 45)])


chk("P6", "|Z(1)|^2 = 176", abs(Z(1)) ** 2, mp.mpf(4 * Nd), mp.mpf("1e-120"))
chk("P6", "|Z(1)| = 2 sqrt(N_d)", abs(Z(1)), 2 * mp.sqrt(Nd), mp.mpf("1e-120"))
chk("P7", "|Z(1/phi)|^2 = phi^3 - phi^-85", abs(Z(1 / PHI)) ** 2, PHI ** 3 - PHI ** (-85), mp.mpf("1e-120"))
chk("P7", "|Z(phi)|^2 = phi^91 - phi^3", abs(Z(PHI)) ** 2, PHI ** 91 - PHI ** 3, mp.mpf("1e-120"))
chk("P7", "|Z(-phi)|^2 = phi^85 - phi^-3", abs(Z(-PHI)) ** 2, PHI ** 85 - PHI ** (-3), mp.mpf("1e-120"))

# ---------------------------------------------------------------- P8/P9
print("\n[P8/P9] M8 exact product identities")
q = mp.fprod([1 - g(n) / 2 for n in range(1, 45) if n != 22])
chk("P8", "Pi_{n!=22}(1-gamma_n/2) = N_d/2^43", q, mp.mpf(Nd) / mp.mpf(2) ** 43, mp.mpf("1e-120"))
c43 = mp.fprod([mp.cos(mp.pi * mp.mpf(n) / N) for n in range(1, 44)])
chk("P9", "Pi_{n=1..43} cos(pi n/88) = sqrt(N_d)/2^43", c43, mp.sqrt(Nd) / mp.mpf(2) ** 43, mp.mpf("1e-120"))

# ---------------------------------------------------------------- P10
print("\n[P10] Chebyshev product identity (small N first, then N=88)")


def prod_id(u, n):
    return mp.fprod([u - 2 * mp.cos(2 * mp.pi * k / n) for k in range(n)])


for n in (2, 3, 4, 5, 6):
    for u in (mp.mpf("0.3"), mp.mpf(1) / 3, mp.mpf("2.7")):
        lhs = prod_id(u, n)
        rhs = 2 * (mp.chebyt(n, u / 2) - 1)
        chk("P10", "N=%d u=%s identity" % (n, mp.nstr(u, 6)), lhs, rhs, mp.mpf("1e-120"))
for u in (mp.mpf(1), PHI ** 2, mp.mpf(-1), mp.mpf("0.5"), mp.mpf(3)):
    # NOTE convention split (pitfall: two different 'u'):
    #   I1 uses the 2cos-scale variable: Pi_k(u - 2cos) = 2(T_N(u/2) - 1), roots at 2cos.
    #   P(x) has roots at gamma_k = 2 - 2cos  =>  Pi_k(x - gamma_k) = 2(T_N(x/2 - 1) - 1).
    # The N=88 line must therefore build the PRODUCT OVER gamma, not over 2cos.
    prod_gamma = mp.fprod([u - 2 + 2 * mp.cos(2 * mp.pi * k / N) for k in range(N)])
    chk("P10", "N=88 product-over-gamma vs Chebyshev P-form (x=%s)" % mp.nstr(u, 8),
        prod_gamma, 2 * (mp.chebyt(88, u / 2 - 1) - 1), mp.mpf("1e-110"))

# ---------------------------------------------------------------- P11
print("\n[P11] target definitions (sanity: dex readout only)")
T1 = mp.mpf("4.3758067e20")
T2 = mp.mpf("1.8019e40")
T3a = mp.mpf("6.8717e9")
T3b = mp.mpf("6.417006419e9")
for nm, tv in (("T1 M_Pl/M0", T1), ("T2 N_O38", T2), ("T3a M0/E_kchain", T3a), ("T3b M0/E_kchain(M8)", T3b)):
    print("  %-22s = %-16s  log10 = %s" % (nm, mp.nstr(tv, 10), mp.nstr(mp.log10(tv), 10)))
CHECKS.append(("P11", "target dex order T3a vs T3b differ by log10", abs(mp.log10(T3a) - mp.log10(T3b)) > mp.mpf("0.02"),
               mp.nstr(mp.log10(T3a) - mp.log10(T3b), 8), ">0.02", "both reported (see docs/00 §3)"))

# ---------------------------------------------------------------- P12
print("\n[P12] cross-record cited constants ([REF]; recomputed here so that every number quoted in")
print("      01_problem_record §二 is machine-traceable inside this record's data/ or logs/)")
# (a) O31 (v10) f_IDCM(0) = Pi_{n=1..44} n/(n+1/2)  -- the Hadamard precedent quoted in §二
fidcm0 = mp.fprod([mp.mpf(n) / (n + mp.mpf("0.5")) for n in range(1, 45)])
chk("P12", "O31 f_IDCM(0) = Pi n/(n+1/2) = 0.132478387258588", fidcm0, mp.mpf("0.132478387258588"),
    mp.mpf("1e-14"), "cross-record [REF] O31, recomputed from its own definition")
# (b) the §二 diagnostic ratio: M_Pl/M0 divided by |Z(phi)|^2 = phi^91 - phi^3
Zphi2 = abs(mp.fprod([1 - PHI * mp.expj(2 * mp.pi * n / N) for n in range(1, 45)])) ** 2
ratio = T1 / Zphi2
chk("P12", "M_Pl/M0 / |Z(phi)|^2 = 41.9936 (the 42x 'decade coincidence')", ratio, mp.mpf("41.9936"),
    mp.mpf("1e-5"), "quoted in 01_problem_record §二 as non-hit")

# ---------------------------------------------------------------- summary
npass = sum(1 for c in CHECKS if c[2])
nfail = len(CHECKS) - npass
print("\n" + "=" * 100)
print("RESULT: %d/%d PASS  (FAIL=%d)" % (npass, len(CHECKS), nfail))

os.makedirs("data", exist_ok=True)
os.makedirs("logs", exist_ok=True)
out = {
    "script": "scripts/00_reproduction_gate.py",
    "dps": mp.mp.dps,
    "pass": npass,
    "fail": nfail,
    "total": len(CHECKS),
    "checks": [
        {"tag": t, "name": n, "ok": o, "value": v, "target": tg, "note": nt} for (t, n, o, v, tg, nt) in CHECKS
    ],
    "targets": {"T1": mp.nstr(T1, 20), "T2": mp.nstr(T2, 20), "T3a": mp.nstr(T3a, 20), "T3b": mp.nstr(T3b, 20)},
    "moments": {str(m): mp.nstr(S[m], 20) for m in S},
    "zero_products": {"p43": mp.nstr(p43, 30), "p44": mp.nstr(p44, 30), "p87": mp.nstr(p87, 30)},
}
out["own_checks"] = {"script": "scripts/00_reproduction_gate.py", "n_pass": npass, "n_total": len(CHECKS), "n_fail": nfail}

with open("data/00_reproduction_gate.json", "w") as f:
    json.dump(out, f, indent=2)
print("json -> data/00_reproduction_gate.json")
raise SystemExit(0 if nfail == 0 else 1)
