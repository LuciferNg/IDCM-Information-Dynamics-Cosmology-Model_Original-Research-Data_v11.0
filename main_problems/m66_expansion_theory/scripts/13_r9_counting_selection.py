#!/usr/bin/python3
# M66 scripts/13_r9_counting_selection.py — R9: counting 權重 vs 對稱不變替代族（端點＋DESI）
# 判據見 docs/32_r9_prereg.md｜mpmath dps=60
import json
from math import gcd
import mpmath as mp

mp.mp.dps = 60
CH = []
def chk(tag, cond, detail=""):
    CH.append((tag, bool(cond), detail)); print(("PASS " if cond else "FAIL ")+tag+"  "+detail)

ln4 = mp.log(4)
sec = lambda n: 1/mp.cos(mp.pi*n/88)
need = mp.pi*18/17 - mp.log(18)/ln4
R = mp.mpf('4129.94'); rd = mp.mpf('147.088303'); Rr = R/rd
data = [(0.510, 13.588, 0.167), (0.706, 17.351, 0.177), (0.934, 21.576, 0.152),
        (1.321, 27.601, 0.318), (1.484, 30.512, 0.760), (2.330, 38.988, 0.531)]

# U1: Galois orbits by gcd(n,88)
from collections import defaultdict
orb = defaultdict(list)
for n in range(1, 45):
    orb[gcd(n, 88)].append(n)
sizes = sorted([len(v) for v in orb.values()], reverse=True)
chk("U1 γ_n (n=1..44) Galois 軌道 = 7 個，sizes 20/10/5/5/2/1/1",
    len(orb) == 7 and sizes == [20, 10, 5, 5, 2, 1, 1] and sum(sizes) == 44,
    f"orbits={len(orb)} sizes={sizes} Σ={sum(sizes)}")

wfs = {"counting": lambda n: 1,
       "per-orbit-equal": lambda n: 1/len(orb[gcd(n, 88)]),
       "w=sec": lambda n: sec(n),
       "w=cos": lambda n: mp.cos(mp.pi*n/88),
       "w=n": lambda n: n,
       "w=1/n": lambda n: 1/n}

def b_K(K, w):
    ws = [w(n) for n in range(1, K+1)]
    return sum(wi*sec(n) for wi, n in zip(ws, range(1, K+1)))/sum(ws)

# U2: counting endpoint
b28 = b_K(28, wfs["counting"])
rel = abs(b28-need)/need
chk("U2 counting b_28 = 1.241418110337，rel dev ≤ 1e−5", rel <= mp.mpf('1e-5'),
    f"b28={mp.nstr(b28,15)} need={mp.nstr(need,15)} rel={mp.nstr(rel,4)}")

# U3: alternative weightings endpoint dev
devs = {}
for nm, w in wfs.items():
    if nm == "counting": continue
    v = b_K(28, w); d = abs(v-need)/need; devs[nm] = (v, d)
    print(f"  {nm:16s} b28={mp.nstr(v,10)} dev={mp.nstr(d,4)}")
chk("U3 替代權重端點偏差全部 ≥ 1e−2", all(d >= mp.mpf('1e-2') for _, d in devs.values()),
    "; ".join(f"{nm}:{mp.nstr(d,3)}" for nm, (_, d) in devs.items()))

# U4: DESI chi2 by weighting
def chi2(w):
    c = 0
    for z, obs, sig in data:
        zm = mp.mpf(str(z)); l = mp.log(1+zm)/ln4
        q = 7*zm/17 + mp.mpf('0.5'); K = 21 + int(mp.floor(q))
        b = b_K(K, w)
        E = 1 + l + (b-1)*(1 - mp.power(4, -6*l))
        pred = Rr*(zm/(1+zm))*E
        c += ((pred-obs)/sig)**2
    return c

chis = {}
for nm, w in wfs.items():
    c = chi2(w); chis[nm] = c
    print(f"  {nm:16s} χ²_DESI={mp.nstr(c,6)}")
alt = [c for nm, c in chis.items() if nm != "counting"]
chk("U4 counting 為唯一最低：χ²=3.626，其餘 Δχ² ≥ 2.3",
    chis["counting"] < min(alt) and min(alt) - chis["counting"] >= mp.mpf('2.3'),
    f"counting={mp.nstr(chis['counting'],5)}; min_alt={mp.nstr(min(alt),5)} (Δ={mp.nstr(min(alt)-chis['counting'],4)})")

npass = sum(1 for _, o, _ in CH if o)
print(f"\nRESULT {npass}/{len(CH)} PASS")
out = {"date": "2026-12-31", "script": "scripts/13_r9_counting_selection.py",
       "orbits": {str(k): len(v) for k, v in sorted(orb.items())},
       "need": str(need), "b28_counting": str(b28),
       "devs": {k: str(v[1]) for k, v in devs.items()},
       "chi2": {k: str(v) for k, v in chis.items()},
       "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CH],
       "npass": npass, "ntotal": len(CH)}
with open("data/13_r9_counting_selection.json", "w") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("wrote data/13_r9_counting_selection.json")
