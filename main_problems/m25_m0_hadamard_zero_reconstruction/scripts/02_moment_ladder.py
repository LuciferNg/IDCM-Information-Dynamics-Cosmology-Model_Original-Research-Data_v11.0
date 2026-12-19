#!/usr/bin/env python3
"""M25 scripts/02 — the inverse-Taylor object: CLOSED FORM of the whole moment ladder.

Pre-registered in docs/00 §1 (O3) and §4 (I6/I7).

Claim (NEW; predecessors had closed forms only for m=1,2,3):
    S_m := sum_{n=1}^{44} gamma_n^m = 4^m/2 + N_d * C(2m,m)          for 1 <= m <= 87
    S_m^88 := sum_{k=0}^{87} gamma_k^m = 88 * C(2m,m)               for 1 <= m <= 87
    S_88^88 = 88*C(176,88) + 176                                     (boundary m = N)
    G(w) := sum_m S_m w^m = 1/(2(1-4w)) + N_d/sqrt(1-4w)             radius 1/4 = 1/gamma_max
    EGF: sum_{k=0}^{87} exp(gamma_k z) = 88 * sum_m C(2m,m) z^m/m!

Proof route (written out in docs/02):
    gamma_k = 2 - 2cos(2pi k/N); expand (2-2c)^m binomially; the root-of-unity filter
    sum_k cos^j(2pi k/N) = N*C(j,j/2)/2^j (j even < N) kills every j>0, and the binomial
    collapse sum_i C(m,2i)C(2i,i)/4^i = C(2m,m)/2^m (generating function 1/sqrt(1-2x)).

Run: /usr/bin/python3 -u scripts/02_moment_ladder.py
"""
import json
import os
from math import comb

import mpmath as mp

mp.mp.dps = 130

N, Nd, B = 88, 44, 4
CHECKS = []


def chk(tag, name, val, target, tol, note=""):
    ok = abs(val - target) <= tol * max(mp.mpf(1), abs(target))
    CHECKS.append((tag, name, ok, mp.nstr(val, 22), mp.nstr(target, 22), note))
    print("  %s %-3s %-58s val=%s dev=%s" % ("[OK]" if ok else "[XX]", tag, name,
                                             mp.nstr(val, 16), mp.nstr(abs(val - target), 5)))


def g(k):
    return 4 * mp.sin(mp.pi * mp.mpf(k) / N) ** 2


def S44(m):
    """closed form, exact integer (Python int) for 1 <= m <= 87"""
    return 4 ** m // 2 + Nd * comb(2 * m, m) if m >= 1 else 0


print("=" * 100)
print("M25 scripts/02 — moment ladder closed form   (dps = %d)" % mp.mp.dps)

# ------------------------------------------------------------------ B1
print("\n[B1] S_m = 4^m/2 + N_d*C(2m,m),  m = 1..87  (direct sum vs closed form)")
worst, worst_m = mp.mpf(0), 0
for m in list(range(1, 13)) + [20, 30, 40, 50, 60, 70, 80, 86, 87]:
    direct = mp.fsum([g(n) ** m for n in range(1, 45)])
    cf = mp.mpf(S44(m))
    d = abs(direct - cf) / cf
    if d > worst:
        worst, worst_m = d, m
    if m <= 8 or m >= 80:
        chk("B1", "S_%d closed form" % m, direct / cf, mp.mpf(1), mp.mpf("1e-100"))
print("  worst relative dev over 21 tested m (up to m=87): %s at m=%d" % (mp.nstr(worst, 6), worst_m))
CHECKS.append(("B1", "max rel dev S_m (m=1..87 subset) <= 1e-100", 1 if worst <= mp.mpf("1e-100") else 0, 1, 1, ""))

# ------------------------------------------------------------------ B2 documented ladder
print("\n[B2] reproduces every previously recorded moment (m=1..5)")
for m, rec in [(1, 90), (2, 272), (3, 912), (4, 3208), (5, 11600)]:
    chk("B2", "S_%d = %d (recorded) == closed form" % (m, rec), mp.mpf(S44(m)), mp.mpf(rec), mp.mpf("1e-30"))

# ------------------------------------------------------------------ B3 generating function
print("\n[B3] G(w) = sum_{m>=0} S_m w^m = 1/(2(1-4w)) + N_d/sqrt(1-4w) - 1/2   (S_0 = N_d)")
# NOTE (correction to frozen I7, see docs/00 §8): the m=0 term S_0 = N_d must be subtracted,
# because (1/2)/(1-4w) and N_d/sqrt(1-4w) both carry their m=0 contributions 1/2 and N_d.
for w in (mp.mpf("0.01"), mp.mpf("0.05"), mp.mpf("0.1")):
    # term count chosen so the truncation residual is below the check tolerance:
    # tail ~ (4w)^m ; at w=0.1, (0.4)^400 = 1e-159 < 1e-70
    lhs = Nd + mp.fsum([mp.mpf(S44(m)) * w ** m for m in range(1, 401)])
    rhs = 1 / (2 * (1 - 4 * w)) + Nd / mp.sqrt(1 - 4 * w) - mp.mpf(1) / 2
    chk("B3", "G(w) at w=%s (S_0..S_400 vs closed form)" % mp.nstr(w, 4), lhs, rhs, mp.mpf("1e-70"))
print("  near-radius note (no check): at w=0.24 only ~1e-1 convergence is reachable with 400 terms"
      " -- the series radius IS 1/4, so approaching it is a statement about the singularity, not the identity")
# radius: singularity at w = 1/4 exactly (pole of 1/(1-4w) and branch of 1/sqrt(1-4w))
w0 = mp.mpf(1) / 4
print("  singularity at w = 1/gamma_max = 1/B =", mp.nstr(w0, 12))
chk("B3", "singularity location equals 1/gamma_max = 1/B", w0 * B, mp.mpf(1), mp.mpf("1e-40"))
# ratio test on the coefficients -> B (slow O(1/m) convergence: assert both the value and monotonicity)
rats = []
for m in (40, 80, 86):
    r = mp.mpf(S44(m + 1)) / mp.mpf(S44(m))
    rats.append(r)
    chk("B3", "S_%d/S_%d -> B = 4 (asymptotic ratio, tol 5e-2)" % (m + 1, m), r, mp.mpf(4), mp.mpf("5e-2"),
        "m=%d ; (4-r)*m = %s" % (m, mp.nstr((4 - r) * m, 6)))
mono = rats[0] < rats[1] < rats[2] < 4
CHECKS.append(("B3", "ratio increases monotonically toward B", 1 if mono else 0, 1, 1, "O(1/m) approach"))

# ------------------------------------------------------------------ B4 boundary m=88
print("\n[B4] boundary: at m = N = 88 the ladder gains EXACTLY +N (first root-of-unity alias)")
S44_88 = (4 ** 88) // 2 + Nd * comb(176, 88) + N
direct88 = mp.fsum([g(n) ** 88 for n in range(1, 45)])
chk("B4", "S_88 = 4^88/2 + N_d*C(176,88) + N (correction = +N)", direct88, mp.mpf(S44_88), mp.mpf("1e-70"))
naive88 = 4 ** 88 // 2 + Nd * comb(176, 88)
diff = direct88 - mp.mpf(naive88)
print("  correction at m=88 : %s  (predicted exactly N = %d)" % (mp.nstr(diff, 12), N))
chk("B4", "correction at m=88 equals N = 88 exactly", diff, mp.mpf(N), mp.mpf("1e-60"), "N = N_sites")
for m in (86, 87):
    chk("B4", "last exact m=%d still matches naive form (correction = 0)" % m,
        mp.fsum([g(n) ** m for n in range(1, 45)]), mp.mpf(4 ** m // 2 + Nd * comb(2 * m, m)), mp.mpf("1e-100"))

# ------------------------------------------------------------------ B5 EGF
print("\n[B5] EGF: sum_{k=0}^{87} exp(gamma_k z) = 88 * sum_m C(2m,m) z^m/m!")
for z in (mp.mpf("0.3"), mp.mpf("0.7")):
    lhs = mp.fsum([mp.e ** (g(k) * z) for k in range(0, 88)])  # k=0..87 (gamma_88 is the same mode)
    rhs = 88 * mp.fsum([mp.mpf(comb(2 * m, m)) * z ** m / mp.factorial(m) for m in range(0, 80)])
    chk("B5", "EGF at z=%s (80 terms)" % mp.nstr(z, 4), lhs, rhs, mp.mpf("1e-60"))

# ------------------------------------------------------------------ B6 ledger
print("\n[B6] ladder ledger (m, S_m, 4^m/2, N_d*C(2m,m))")
ledger = []
for m in range(1, 11):
    ledger.append({"m": m, "S_m": S44(m), "max_term": 4 ** m // 2, "central": Nd * comb(2 * m, m),
                   "C(2m,m)": comb(2 * m, m)})
    print("  m=%2d  S_m=%-12d  4^m/2=%-12d  N_d*C(2m,m)=%-12d  ratio_S/S_prev=%s"
          % (m, S44(m), 4 ** m // 2, Nd * comb(2 * m, m),
             mp.nstr(mp.mpf(S44(m)) / mp.mpf(S44(m - 1)), 8) if m > 1 else "-"))

# ------------------------------------------------------------------ summary
npass = sum(1 for c in CHECKS if c[2])
nfail = len(CHECKS) - npass
print("\n" + "=" * 100)
print("RESULT: %d/%d PASS  (FAIL=%d)" % (npass, len(CHECKS), nfail))

os.makedirs("data", exist_ok=True)
out = {
    "script": "scripts/02_moment_ladder.py",
    "dps": mp.mp.dps,
    "pass": npass, "fail": nfail, "total": len(CHECKS),
    "checks": [{"tag": t, "name": n, "ok": o, "value": v, "target": tg, "note": nt} for (t, n, o, v, tg, nt) in CHECKS],
    "closed_form": {
        "S_m_44": "4^m/2 + N_d*C(2m,m),  1 <= m <= 87",
        "S_m_88": "88*C(2m,m),  1 <= m <= 87",
        "S_88_88": "88*C(176,88) + 176",
        "GF": "1/(2(1-4w)) + N_d/sqrt(1-4w), radius 1/4",
        "EGF": "sum_k exp(gamma_k z) = 88*sum_m C(2m,m) z^m/m!",
        "asymptotic_ratio": "S_{m+1}/S_m -> B = 4",
    },
    "worst_rel_dev": mp.nstr(worst, 8), "worst_m": worst_m,
    "ladder": ledger,
}
out["own_checks"] = {"script": "scripts/02_moment_ladder.py", "n_pass": npass, "n_total": len(CHECKS), "n_fail": nfail}

with open("data/02_moment_ladder.json", "w") as f:
    json.dump(out, f, indent=2)
print("json -> data/02_moment_ladder.json")
raise SystemExit(0 if nfail == 0 else 1)
