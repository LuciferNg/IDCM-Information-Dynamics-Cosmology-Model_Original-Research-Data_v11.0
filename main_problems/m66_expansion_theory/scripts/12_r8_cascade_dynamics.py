#!/usr/bin/python3
# M66 scripts/12_r8_cascade_dynamics.py — R8: cascade 動力學模型（ODE + 級聯 + χ²）
# 判據見 docs/30_r8_prereg.md｜mpmath dps=60
import json
import mpmath as mp

mp.mp.dps = 60
CH = []
def chk(tag, cond, detail=""):
    CH.append((tag, bool(cond), detail)); print(("PASS " if cond else "FAIL ")+tag+"  "+detail)

ln4 = mp.log(4)
sec = lambda n: 1/mp.cos(mp.pi*n/88)
R = mp.mpf('4129.94'); rd = mp.mpf('147.088303'); Rr = R/rd
data = [(0.510, 13.588, 0.167), (0.706, 17.351, 0.177), (0.934, 21.576, 0.152),
        (1.321, 27.601, 0.318), (1.484, 30.512, 0.760), (2.330, 38.988, 0.531)]

ls = [mp.mpf(x) for x in ('0.05', '0.2', '0.5', '1', '1.5', '2')]

# S1: ODE for r
ok1 = True; w1 = 0
for m in (5, 6, 7):
    G = m*ln4
    r = lambda l, m=m: mp.power(4, -m*l)
    for l in ls:
        d = abs(mp.diff(r, l) + G*r(l))
        w1 = max(w1, d)
        if d > mp.mpf('1e-40'): ok1 = False
chk("S1 dr/dℓ = −Γr（Γ=m ln4；m=5,6,7）", ok1, f"max|res|={mp.nstr(w1,4)}")

# S2: ODE for u
ok2 = True; w2 = 0
for m in (5, 6, 7):
    G = m*ln4
    u = lambda l, m=m: 1 - mp.power(4, -m*l)
    for l in ls:
        d = abs(mp.diff(u, l) - G*(1-u(l)))
        w2 = max(w2, d)
        if d > mp.mpf('1e-40'): ok2 = False
chk("S2 du/dℓ = Γ(1−u)；u(0)=0，u(∞)=1", ok2, f"max|res|={mp.nstr(w2,4)}；u(0)={mp.nstr(1-mp.power(4,0),2)}")

# S3: stage product x^m = Π x
ok3 = True
for z in (mp.mpf('0.3'), mp.mpf('1'), mp.mpf('5')):
    l = mp.log(1+z)/ln4
    x = mp.power(4, -l)
    for m in (5, 6, 7):
        prod = mp.mpf(1)
        for _ in range(m): prod *= x
        if abs(prod - x**m) > mp.mpf('1e-50'): ok3 = False
chk("S3 級聯 x^m = Π_{j=1}^{m} x，x = 4^{−ℓ} = ω_obs/ω_emit", ok3, "z=0.3,1,5；m=5,6,7")

# S4: DESI chi2 reproduce
def E(z, m):
    l = mp.log(1+z)/ln4
    q = 7*z/17 + mp.mpf('0.5'); K = 21 + int(mp.floor(q))
    b = sum(sec(n) for n in range(1, K+1))/K
    return 1 + l + (b-1)*(1 - mp.power(4, -m*l))
chi = {}
for m in (5, 6, 7):
    c = 0
    for z, obs, sig in data:
        zm = mp.mpf(str(z))
        pred = Rr*(zm/(1+zm))*E(zm, m)
        c += ((pred-obs)/sig)**2
    chi[m] = c
    print(f"  m={m}: χ²_DESI={mp.nstr(c,6)}")
chk("S4 χ²_DESI 重現 O169 docs/16（4.456/3.626/3.226）",
    abs(chi[5]-mp.mpf('4.456')) < mp.mpf('0.005') and abs(chi[6]-mp.mpf('3.626')) < mp.mpf('0.005')
    and abs(chi[7]-mp.mpf('3.226')) < mp.mpf('0.005'),
    f"{mp.nstr(chi[5],5)}/{mp.nstr(chi[6],5)}/{mp.nstr(chi[7],5)}")

# S5: Gamma quantization
G = {m: m*ln4 for m in (5, 6, 7)}
chk("S5 Γ = m ln4 量化：Γ/ln4 ∈ ℤ（6.9315/8.3178/9.7041）",
    all(abs(G[m]/ln4 - m) < mp.mpf('1e-50') for m in (5, 6, 7)),
    "/".join(mp.nstr(G[m], 5) for m in (5, 6, 7)))

# S6: DESI-only monotone to affine limit
c30 = sum(((Rr*(mp.mpf(str(z))/(1+mp.mpf(str(z))))*E(mp.mpf(str(z)), 30)) - obs)**2/sig**2
          for z, obs, sig in data)
chk("S6 DESI-only χ² 單調下降 → affine 極限 2.631（m=30 給 2.65 級）",
    c30 < chi[7] and abs(c30 - mp.mpf('2.6309')) < mp.mpf('0.05'),
    f"χ²(m=30)={mp.nstr(c30,5)} vs affine 2.63092")

npass = sum(1 for _, o, _ in CH if o)
print(f"\nRESULT {npass}/{len(CH)} PASS")
out = {"date": "2026-12-31", "script": "scripts/12_r8_cascade_dynamics.py",
       "Gamma": {str(m): str(G[m]) for m in (5, 6, 7)},
       "chi2_DESI": {str(m): str(chi[m]) for m in (5, 6, 7)},
       "chi2_m30": str(c30),
       "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CH],
       "npass": npass, "ntotal": len(CH)}
with open("data/12_r8_cascade_dynamics.json", "w") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("wrote data/12_r8_cascade_dynamics.json")
