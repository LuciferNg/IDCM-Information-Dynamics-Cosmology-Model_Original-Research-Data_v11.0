"""M25 probe-2 — RECONSTRUCTION of the session-start exploration probe (second pass).

Provenance (honest label): original lived in the session scratch dir
(/home/wsl/.hermes/cache/scratch/m25_probe2.py), pruned before archival. This is a
verbatim reconstruction. Its role: fix the 89-factor indexing bug of probe-1
(∏ k=0..88 double-counts γ_0 = γ_88) and read the target GEOMETRY only.
Its outputs are recorded in docs/03 §5/§6/§7 — archived as a probe (【doc-only】, no JSON).

The target scan proper (with the frozen point sets) is scripts/03, run AFTER docs/00.

Run: /usr/bin/python3 -u scripts/oneoff/probes_M25/m25_probe2.py
"""
import mpmath as mp
from fractions import Fraction
mp.mp.dps = 120

N, Nd, B = 88, 44, 4
phi = (1 + mp.sqrt(5)) / 2

def P(x):
    return 2 * (mp.chebyt(N, x / 2 - 1) - 1)

def P_prod(x):
    return mp.fprod([x - 2 + 2 * mp.cos(2 * mp.pi * k / N) for k in range(0, N)])

print("== product(0..87) vs cheb ==")
for x in [mp.mpf(1), phi**2, mp.mpf(-1), mp.mpf("0.5"), mp.mpf(3), mp.mpf("2.5"), 1j]:
    a, b = P_prod(x), P(x)
    print(f"x={mp.nstr(x,10):>12} prod={mp.nstr(a,18):>24} cheb={mp.nstr(b,18):>24} reldev={mp.nstr(abs(a-b)/max(mp.mpf(1),abs(b)),5)}")

targets = {"M_Pl/M0": mp.mpf("4.3758067e20"), "N_O38": mp.mpf("1.8019e40"), "M0/E_kchain": mp.mpf("6.8717e9")}

print("\n== pre-registered 11 points ==")
pts = {"1": mp.mpf(1), "-1": mp.mpf(-1), "phi": phi, "-phi": -phi, "1/phi": 1/phi,
       "phi^2": phi**2, "1/phi^2": 1/phi**2, "2": mp.mpf(2), "1/2": mp.mpf("0.5"),
       "i": 1j, "pi": mp.pi}
for name, x in pts.items():
    v = P(x)
    print(f"x={name:>7}  x={mp.nstr(x,10):>14}  P={mp.nstr(v,14):>26}  |P|={mp.nstr(abs(v),10):>14}")
    for tn, tv in targets.items():
        rel = abs(abs(v) - tv) / tv
        if rel < mp.mpf("1e-2"):
            print("     *** near", tn, mp.nstr(rel, 6))

print("\n== required x for each target: |P(x)| = T, x>4 ==")
for tn, tv in targets.items():
    y = mp.cosh(mp.acosh(tv / 2 + 1) / 88)
    x = 2 + 2 * y
    print(f"{tn:>12}: T={mp.nstr(tv,8):>12}  y={mp.nstr(y,20)}  x*={mp.nstr(x,20)}  (band top x=4, excess={mp.nstr(x-4,6)})")
    print(f"              y^2-1 = {mp.nstr(y**2-1,20)}   y+sqrt(y^2-1) = {mp.nstr(y+mp.sqrt(y**2-1),20)}")

print("\n== exact values at rational angles x=2+2cos(r pi) ==")
for r in [Fraction(1,3), Fraction(1,2), Fraction(2,3), Fraction(1,5), Fraction(2,5), Fraction(3,5), Fraction(4,5),
          Fraction(1,6), Fraction(5,6), Fraction(1,4), Fraction(3,4), Fraction(1,7), Fraction(2,7), Fraction(1,8),
          Fraction(3,8), Fraction(1,10), Fraction(3,10), Fraction(1,11), Fraction(2,11)]:
    x = 2 + 2 * mp.cos(mp.pi * float(r))
    v = P(x)
    print(f"r={str(r):>5}  x={mp.nstr(x,12):>18}  P={mp.nstr(v,16):>26}")

print("\n== trace identity: M0 = tr(mhat)/tr(L) ==")
print("sum gamma (n=1..44) =", mp.nstr(mp.fsum([4 * mp.sin(mp.pi * n / N)**2 for n in range(1, 45)]), 12))
