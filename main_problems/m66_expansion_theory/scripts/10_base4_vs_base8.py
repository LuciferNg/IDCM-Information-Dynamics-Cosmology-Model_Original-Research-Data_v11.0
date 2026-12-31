#!/usr/bin/python3
# M66 scripts/10_base4_vs_base8.py — 「為何 4^ℓ 唔係 8^ℓ」機核：base 4 vs base 8 之 DESI χ²
# 2026-12-31｜doc: docs/23_base8_rejection.md
import json
import mpmath as mp

mp.mp.dps = 40
sec = lambda n: 1/mp.cos(mp.pi*n/88)
R = mp.mpf('4129.94'); rd = mp.mpf('147.088303'); Rr = R/rd

def E(z, base, m=6):
    ell = mp.log(1+z)/mp.log(base)
    q = 7*z/17 + mp.mpf('0.5')
    K = 21 + int(mp.floor(q))
    b = sum(sec(n) for n in range(1, K+1))/K
    return 1 + ell + (b-1)*(1 - mp.power(4, -m*ell))

data = [(0.510, 13.588, 0.167), (0.706, 17.351, 0.177), (0.934, 21.576, 0.152),
        (1.321, 27.601, 0.318), (1.484, 30.512, 0.760), (2.330, 38.988, 0.531)]

out = {}
for base in (4, 8):
    chi2 = 0
    pulls = []
    for z, obs, sig in data:
        pred = Rr*(z/(1+z))*E(mp.mpf(str(z)), base)
        pull = float((pred-obs)/sig)
        pulls.append(pull)
        chi2 += pull**2
    out[str(base)] = {"chi2": float(chi2), "pulls": pulls}
    print(f"base={base}: chi2={mp.nstr(chi2,6)}  pulls={[round(p,2) for p in pulls]}")

# mass ladder identity 8^ℓ = (4^ℓ)^{3/2}
print("8^3 =", 8**3, " (4^3)^{3/2} =", (4**3)**1.5)
out["mass_ladder_identity"] = "8^l = (4^l)^{3/2} exact (512=512)"
with open("data/10_base4_vs_base8.json", "w") as f:
    json.dump(out, f, indent=1)
print("wrote data/10_base4_vs_base8.json")
