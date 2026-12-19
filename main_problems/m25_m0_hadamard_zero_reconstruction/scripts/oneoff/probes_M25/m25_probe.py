"""M25 probe-1 — RECONSTRUCTION of the session-start exploration probe.

Provenance (honest label): the original file lived in the session scratch dir
(/home/wsl/.hermes/cache/scratch/m25_probe.py) and was pruned before archival.
This copy is a verbatim reconstruction of the code that produced the object-level
numbers quoted in docs/01 (§5), docs/02 (§3) and docs/03 (§1/§4); its outputs are
recorded in those docs, so it is archived as a probe only (【doc-only】, no JSON).

Purpose at the time: confirm object-level numbers BEFORE writing the frozen contract.
No target comparison happened here (that is scripts/03, after freezing).

Run: /usr/bin/python3 -u scripts/oneoff/probes_M25/m25_probe.py
"""
import mpmath as mp
from math import comb
mp.mp.dps = 150

N = 88
Nd = 44
B = 4

def gamma(m, k):
    return 4 * mp.sin(mp.pi * mp.mpf(k) / N) ** 2

# ---- 1. moment ladder -------------------------------------------------
print("== moment ladder: sum_{n=1..44} gamma_n^m ==")
for m in range(1, 9):
    s = mp.fsum([gamma(m, n) ** m for n in range(1, 45)])
    closed = mp.mpf(4) ** m / 2 + Nd * comb(2 * m, m)
    print(f"m={m:2d}  direct={mp.nstr(s,20)}  closed={mp.nstr(closed,20)}  dev={mp.nstr(abs(s-closed),5)}")

# full 88 set
print("\n== sum_{k=0..87} gamma_k^m ==")
for m in [1, 2, 3, 4, 5]:
    s88 = mp.fsum([gamma(m, k) ** m for k in range(0, 89)])
    print(f"m={m} s88={mp.nstr(s88,20)}  2*S44-gamma44^m={mp.nstr(2*(mp.mpf(4)**m/2+Nd*comb(2*m,m))-mp.mpf(4)**m,20)}")

# ---- 2. zero products --------------------------------------------------
p43 = mp.fprod([gamma(1, n) for n in range(1, 44)])
p44 = p43 * 4
p87 = mp.fprod([gamma(1, n) for n in range(1, 88)])
print("\n== zero products ==")
print("Pi_{1..43} g =", mp.nstr(p43, 25), "  Nd=44")
print("Pi_{1..44} g =", mp.nstr(p44, 25), "  4Nd=176")
print("Pi_{1..87} g =", mp.nstr(p87, 25), "  88^2=7744")

# ---- 3. Z(z) identities ------------------------------------------------
phi = (1 + mp.sqrt(5)) / 2
def Z(z):
    return mp.fprod([1 - z * mp.e ** (2j * mp.pi * n / N) for n in range(1, 45)])

print("\n== |Z(z)|^2 identities ==")
print("|Z(1)|^2      =", mp.nstr(abs(Z(1)) ** 2, 25), " vs 176")
print("|Z(1/phi)|^2  =", mp.nstr(abs(Z(1 / phi)) ** 2, 25), " vs phi^3-phi^-85 =", mp.nstr(phi**3 - phi**(-85), 25))
print("|Z(phi)|^2    =", mp.nstr(abs(Z(phi)) ** 2, 25), " vs phi^91-phi^3  =", mp.nstr(phi**91 - phi**3, 25))
print("|Z(-phi)|^2   =", mp.nstr(abs(Z(-phi)) ** 2, 25), " vs phi^85-phi^-3 =", mp.nstr(phi**85 - phi**(-3), 25))
print("|Z(1)|        =", mp.nstr(abs(Z(1)), 25), " vs 2*sqrt(Nd)=", mp.nstr(2 * mp.sqrt(Nd), 25))

# ---- 4. P(x) two routes ------------------------------------------------
def P_prod(x):
    return mp.fprod([x - 2 + 2 * mp.cos(2 * mp.pi * k / N) for k in range(0, 89)])

def P_cheb(x):
    return 2 * (mp.chebyt(N, x / 2 - 1) - 1)

print("\n== P(x): direct product vs Chebyshev ==")
for x in [mp.mpf(1), phi ** 2, mp.mpf(-1), mp.mpf("0.5"), mp.mpf(3), mp.mpf(5), mp.mpf("2.5"), mp.mpf(4), mp.mpf(0), 1j]:
    a, b = P_prod(x), P_cheb(x)
    print(f"x={mp.nstr(x,10):>12}  prod={mp.nstr(a,20):>26}  cheb={mp.nstr(b,20):>26}  dev={mp.nstr(abs(a-b),5)}")

# ---- 5. exact closed values -------------------------------------------
print("\n== exact closed values ==")
L176 = phi**176 + phi**(-176)
print("P(1)      =", mp.nstr(P_cheb(1), 25), " vs -3")
print("P(phi^2)  =", mp.nstr(P_cheb(phi**2), 25), " vs -(2+phi)=", mp.nstr(-(2 + phi), 25))
print("P(-1)     =", mp.nstr(P_cheb(-1) + 2, 60)[:40], " ... (P+2)")
print("L176-2    =", mp.nstr(L176 - 2, 60)[:40], " ...")
print("rel dev P(-1) vs L176-2 =", mp.nstr(abs(P_cheb(-1) - (L176 - 2)) / L176, 10))

# ---- 6. zeros ---------------------------------------------------------
print("\n== zeros: P(gamma_k) ==")
mx = mp.mpf(0)
for k in range(0, 89):
    mx = max(mx, abs(P_cheb(gamma(1, k))))
print("max |P(gamma_k)| =", mp.nstr(mx, 10))

# ---- 7. band range + critical points ---------------------------------
print("\n== band range / critical points ==")
xs = [mp.mpf(4) * i / 20000 for i in range(20001)]
vals = [P_cheb(x) for x in xs]
print("min P on [0,4] =", mp.nstr(min(vals), 15), "  max P =", mp.nstr(max(vals), 15))
for k in [1, 2, 3, 4]:
    xk = 2 + 2 * mp.cos(mp.pi * k / N)
    print(f"critical k={k}  x={mp.nstr(xk,12)}  P={mp.nstr(P_cheb(xk),20)}")

# ---- 8. Mahler measure -------------------------------------------------
Mh = mp.fprod([max(mp.mpf(1), gamma(1, k)) for k in range(0, 89)])
print("\nMahler(P) =", mp.nstr(Mh, 20))
print("Pi_{1..14} g =", mp.nstr(mp.fprod([gamma(1, k) for k in range(1, 15)]), 20))
