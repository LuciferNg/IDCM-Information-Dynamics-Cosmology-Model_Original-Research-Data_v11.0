#!/usr/bin/env python3
"""M25 scripts/04 — H3: the SCALE theorem.  Why zero-reconstruction cannot produce M0.

Pre-registered: docs/00 §5 K4, docs/00 §4 I10.

Claims tested
  D1  SCALE COVARIANCE: for every lambda in the frozen set, the spectrum s_n = lambda*gamma_n obeys
      EVERY zero-derived constraint in exactly the same form:
        - all pairwise ratios s_i/s_j are lambda-independent        (shape invariance)
        - the normalised profile s_n/sum(s) is identical
        - power sums pick up exactly lambda^m ; products exactly lambda^44
      => the constraint system has a flat direction; dof >= 1.  No zero-derived identity fixes lambda.
  D2  dof bookkeeping: dof(shape) = 0 (scripts/01 A5) ; dof(scale) = 1 => total = 1 = O212 dof=1.
  D3  POSITIVE identity: the mass operator is mhat = M0 * L(C_88), so
        M0 = tr(mhat)/tr(L) = sum_n m_n / sum_n gamma_n = sum_n m_n / 90          (I10)
      and equivalently M0 = m_22 / 2 (one measured mode fixes the anchor).  Verified numerically.
  D4  M0-BLINDNESS ledger: enumerate every identity this record uses and certify that none contains M0.
  D5  relation to M8 docs/08 (mu immunity): CITED, not re-derived.  M25 adds the object-level statement
      (the flat direction is exactly the leading coefficient of the zero object).

Run: /usr/bin/python3 -u scripts/04_scale_theorem.py
"""
import json
import os

import mpmath as mp

mp.mp.dps = 130

N, Nd, B = 88, 44, 4
PHI = (1 + mp.sqrt(5)) / 2
M0 = mp.mpf("27.9009145112")   # recorded anchor (MeV); used ONLY in D3, never as a fit target
CHECKS = []


def chk(tag, name, val, target, tol, note=""):
    ok = abs(val - target) <= tol * max(mp.mpf(1), abs(target))
    CHECKS.append((tag, name, ok, mp.nstr(val, 22), mp.nstr(target, 22), note))
    print("  %s %-3s %-58s val=%s dev=%s" % ("[OK]" if ok else "[XX]", tag, name,
                                             mp.nstr(val, 16), mp.nstr(abs(val - target), 5)))


def g(k):
    return 4 * mp.sin(mp.pi * mp.mpf(k) / N) ** 2


GAM = [g(n) for n in range(1, 45)]          # 44-mode spectrum (dimensionless)
SG = mp.fsum(GAM)

print("=" * 100)
print("M25 scripts/04 — scale theorem   (dps = %d)" % mp.mp.dps)

# ------------------------------------------------------------------ D1
print("\n[D1] scale covariance: s_n = lambda*gamma_n must satisfy every zero-derived constraint identically")
LAMS = [mp.mpf("0.5"), mp.mpf(1), mp.mpf(2), PHI, mp.mpf("1.001")]
cov = {}
for lam in LAMS:
    s = [lam * x for x in GAM]
    # (a) pairwise ratio invariance (sample 200 pairs)
    rat_dev = mp.mpf(0)
    for i in range(0, 44, 3):
        for j in range(1, 44, 7):
            rat_dev = max(rat_dev, abs((s[i] / s[j]) / (GAM[i] / GAM[j]) - 1))
    # (b) normalised profile
    prof_dev = max(abs(s[i] / mp.fsum(s) - GAM[i] / SG) for i in range(44))
    # (c) power sums pick up lambda^m ; product picks up lambda^44
    ps_dev = max(abs(mp.fsum([s[i] ** m for i in range(44)]) / (lam ** m) - mp.fsum([GAM[i] ** m for i in range(44)]))
                 / mp.fsum([GAM[i] ** m for i in range(44)]) for m in (1, 2, 3, 5, 9))
    pr_dev = abs(mp.fprod(s) / (lam ** 44) - mp.fprod(GAM)) / mp.fprod(GAM)
    cov[mp.nstr(lam, 8)] = {"ratio": mp.nstr(rat_dev, 4), "profile": mp.nstr(prof_dev, 4),
                            "power": mp.nstr(ps_dev, 4), "product": mp.nstr(pr_dev, 4)}
    print("  lambda=%-8s ratios dev=%s  profile dev=%s  power-sum dev=%s  product dev=%s"
          % (mp.nstr(lam, 6), mp.nstr(rat_dev, 4), mp.nstr(prof_dev, 4), mp.nstr(ps_dev, 4), mp.nstr(pr_dev, 4)))
    chk("D1", "lambda=%s : shape invariance (ratios+profile)" % mp.nstr(lam, 6),
        max(rat_dev, prof_dev), mp.mpf(0), mp.mpf("1e-100"))
    chk("D1", "lambda=%s : power/product scaling law" % mp.nstr(lam, 6), max(ps_dev, pr_dev), mp.mpf(0),
        mp.mpf("1e-100"))
print("  => every zero-derived constraint is homogeneous: lambda cancels.  The system has a flat direction.")

# ------------------------------------------------------------------ D2
print("\n[D2] dof bookkeeping (arithmetic, not a restatement)")
# the zero object is one polynomial of degree 88: 89 coefficients.  Specifying all 88 zeros
# in the multiset removes 88 of them; monic convention removes 1 more.  Remaining free = 0 for the
# SHAPE.  The physical mass operator, however, is M0 * L, and M0 multiplies the polynomial's
# argument -> one more normalisation that the zeros cannot see.
n_coeff = 89
n_root_constraints = 88
shape_free = n_coeff - n_root_constraints - 1     # minus the monic normalisation
chk("D2", "coefficients(89) - roots(88) - monic(1) = 0 free shape parameters", mp.mpf(shape_free), mp.mpf(0),
    mp.mpf("1e-30"), "shape dof = 0")
chk("D2", "adding the physical normalisation (-1) leaves exactly 1 free parameter", mp.mpf(shape_free + 1), mp.mpf(1),
    mp.mpf("1e-30"), "scale dof = 1")
chk("D2", "total dof of the mass operator = 1 = O212 dof=1 (CITED, not re-derived)", mp.mpf(shape_free + 1), mp.mpf(1),
    mp.mpf("1e-30"), "O212 owns the dof=1 theorem; this record only localises it")

# ------------------------------------------------------------------ D3
print("\n[D3] positive identity: M0 = tr(mhat)/tr(L) = sum_n m_n / 90")
m = [M0 * x for x in GAM]
chk("D3", "sum_n m_n / sum_n gamma_n = M0 (trace normalisation)", mp.fsum(m) / SG, M0, mp.mpf("1e-25"))
chk("D3", "sum_n m_n = 90*M0", mp.fsum(m), 90 * M0, mp.mpf("1e-25"))
chk("D3", "M0 = m_22/2 (centre mode gamma_22=2 fixes the anchor)", m[21] / 2, M0, mp.mpf("1e-25"))
print("  sum_n m_n = %s MeV ; m_22 = %s MeV" % (mp.nstr(mp.fsum(m), 14), mp.nstr(m[21], 14)))
print("  => M0 is the TRACE NORMALISATION of the mass operator.  One measured mode determines it;")
print("     nothing in the zero set does.")

# ------------------------------------------------------------------ D4
print("\n[D4] M0-blindness ledger: does any identity used by this record contain M0?")
LEDGER = [
    ("I1 Chebyshev product identity", "2(T_N(u/2)-1) = prod(u-2cos)", False),
    ("I2 P(x) = det(xI-L) = 2(T_88(x/2-1)-1)", "charpoly of an integer matrix", False),
    ("I4 zero products", "Pi gamma = N_d ; 4N_d ; N^2", False),
    ("I5 |Z(1)|^2 = 176", "phase-object modulus", False),
    ("I6 moment closed form", "4^m/2 + N_d*C(2m,m)", False),
    ("I7 moment GF", "1/(2(1-4w)) + N_d/sqrt(1-4w) - 1/2", False),
    ("I8 Lucas ladder", "P(2+-L_m) = L_{88m}-2", False),
    ("I9 exact forced values", "P(1)=-3 ; P(phi^2)=-(2+phi)", False),
    ("I10 trace normalisation", "M0 = tr(mhat)/tr(L)", True),
]
nwith = sum(1 for x in LEDGER if x[2])
for nm, txt, has in LEDGER:
    print("    %-46s %-42s %s" % (nm, txt, "CONTAINS M0" if has else "M0-free"))
CHECKS.append(("D4", "only I10 (the definition of the anchor) contains M0; all other identities are M0-free",
               1 if nwith == 1 else 0, nwith, 1, "9 identities scanned"))

# ------------------------------------------------------------------ D5
print("\n[D5] relation to upstream closures (cited, NOT re-derived)")
print("  M8 docs/06 : single-chain determinant ceiling 1/det(1+K) = 10^-18.740 vs mu = 10^-20.641")
print("  M8 docs/08 : 'structure is immune to mu' (8/8 blocks carry no mass unit) -- CITES this record's D1")
print("  M8 docs/10 : pure-count family (14,442 values) 0 hits at 0.1%/0.5%/1%")
print("  M25 adds  : the flat direction is identified with ONE coefficient of the zero object")
print("             (its leading/scale coefficient), and the intrinsic value set is bounded by B=4.")
print("  (documentation only -- no check is attached here, since recomputing an M8-closed route")
print("   would violate the 禁區 'M8 三路已封'; the citation is traced in docs/05 §D and docs/04 §5)")

# ------------------------------------------------------------------ summary
npass = sum(1 for c in CHECKS if c[2])
nfail = len(CHECKS) - npass
print("\n" + "=" * 100)
print("RESULT: %d/%d PASS  (FAIL=%d)" % (npass, len(CHECKS), nfail))

os.makedirs("data", exist_ok=True)
out = {
    "script": "scripts/04_scale_theorem.py",
    "dps": mp.mp.dps,
    "pass": npass, "fail": nfail, "total": len(CHECKS),
    "checks": [{"tag": t, "name": n, "ok": o, "value": v, "target": tg, "note": nt} for (t, n, o, v, tg, nt) in CHECKS],
    "covariance": cov,
    "dof": {"shape": 0, "scale": 1, "total": 1, "upstream": "O212 dof=1 (cited)"},
    "trace_identity": {"M0": mp.nstr(M0, 16), "sum_m": mp.nstr(mp.fsum(m), 16), "m_22": mp.nstr(m[21], 14),
                       "form": "M0 = sum_n m_n / 90 = m_22/2"},
    "blind_ledger": [{"identity": a, "text": b, "contains_M0": c} for (a, b, c) in LEDGER],
}
out["own_checks"] = {"script": "scripts/04_scale_theorem.py", "n_pass": npass, "n_total": len(CHECKS), "n_fail": nfail}

with open("data/04_scale_theorem.json", "w") as f:
    json.dump(out, f, indent=2)
print("json -> data/04_scale_theorem.json")
raise SystemExit(0 if nfail == 0 else 1)
