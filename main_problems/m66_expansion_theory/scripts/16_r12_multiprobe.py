#!/usr/bin/python3
# M66 scripts/16_r12_multiprobe.py — R12: 多數據集跨集一致 + m 聯合輪廓
# 判據見 docs/38_r12_prereg.md｜mpmath dps=40
import json
import mpmath as mp

mp.mp.dps = 40
CH = []
def chk(tag, cond, detail=""):
    CH.append((tag, bool(cond), detail)); print(("PASS " if cond else "FAIL ")+tag+"  "+detail)

sec = lambda n: 1/mp.cos(mp.pi*n/88)
ln4 = mp.log(4)
R = mp.mpf('4129.94'); rd = mp.mpf('147.088303'); Rr = R/rd
c_l = mp.mpf('299792.458')

def bK(z):
    K = 21 + int(mp.floor(7*z/17 + mp.mpf('0.5')))
    return sum(sec(n) for n in range(1, K+1))/K

def E(l, m, z):
    b = bK(z); return 1 + l + (b-1)*(1 - mp.power(4, -m*l))

def Ep(l, m, z):
    b = bK(z); return 1 + (b-1)*m*ln4*mp.power(4, -m*l)

def DM(z, m):
    zm = mp.mpf(str(z)); l = mp.log(1+zm)/ln4
    return Rr*(1 - mp.power(4, -l))*E(l, m, zm)

def DH(z, m):
    zm = mp.mpf(str(z)); l = mp.log(1+zm)/ln4
    return Rr/((1+zm)*ln4)*(ln4*mp.power(4, -l)*E(l, m, zm) + (1-mp.power(4, -l))*Ep(l, m, zm))

def Hpred(z, m):
    zm = mp.mpf(str(z)); l = mp.log(1+zm)/ln4
    dDdln = ln4*mp.power(4, -l)*E(l, m, zm) + (1-mp.power(4, -l))*Ep(l, m, zm)
    return c_l/(R/((1+zm)*ln4)*dDdln)

eb = [(0.38, 10.23, 0.17, 25.00, 0.76), (0.51, 13.36, 0.21, 22.33, 0.58),
      (0.70, 17.86, 0.33, 19.33, 0.53), (1.48, 30.69, 0.80, 13.26, 0.55),
      (2.33, 37.6, 1.9, 8.93, 0.28)]
cc = [(0.07, 69.0, 19.6), (0.09, 69, 12), (0.12, 68.6, 26.2), (0.17, 83, 8), (0.179, 75, 4),
      (0.199, 75, 5), (0.20, 72.9, 29.6), (0.27, 77, 14), (0.28, 88.8, 36.6), (0.352, 83, 14),
      (0.38, 83, 13.5), (0.4, 95, 17), (0.4004, 77, 10.2), (0.425, 87.1, 11.2), (0.445, 92.8, 12.9),
      (0.47, 89.0, 49.6), (0.4783, 80.9, 9), (0.48, 97, 62), (0.593, 104, 13), (0.68, 92, 8),
      (0.75, 98.8, 33.6), (0.781, 105, 12), (0.875, 125, 17), (0.88, 90, 40), (0.9, 117, 23),
      (1.037, 154, 20), (1.3, 168, 17), (1.363, 160, 33.6), (1.43, 177, 18), (1.53, 140, 14),
      (1.75, 202, 40), (1.965, 186.5, 50.4)]
desi = [(0.510, 13.588, 0.167), (0.706, 17.351, 0.177), (0.934, 21.576, 0.152),
        (1.321, 27.601, 0.318), (1.484, 30.512, 0.760), (2.330, 38.988, 0.531)]

def ce(m):
    t = 0
    for z, dm, sdm, dh, sdh in eb:
        zm = mp.mpf(str(z)); t += ((DM(zm, m)-dm)/sdm)**2 + ((DH(zm, m)-dh)/sdh)**2
    return t
def ccc(m):
    t = 0
    for z, H, sH in cc:
        t += ((Hpred(z, m)-H)/sH)**2
    return t
def cd(m):
    t = 0
    for z, o, s in desi:
        zm = mp.mpf(str(z)); t += ((DM(zm, m)-o)/s)**2
    return t
def joint(m): return ce(m) + ccc(m) + cd(m)

# P1 overlap pulls
pulls = []
for z2, d2, s2, z1, d1, s1 in [(0.510, 13.588, 0.167, 0.51, 13.36, 0.21), (0.706, 17.351, 0.177, 0.70, 17.86, 0.33)]:
    d = d2 - d1; s = mp.sqrt(s2**2 + s1**2); pulls.append((d/s, f"z={z1}: Δ={mp.nstr(d,4)} pull={mp.nstr(d/s,4)}"))
chk("P1 重疊點 DESI DR2 vs eBOSS DR16：|pull| < 2σ", all(abs(p) < 2 for p, _ in pulls),
    "; ".join(t for _, t in pulls))

# P2 profile min (scan 3..12 step 0.1)
b = (None, None); m = mp.mpf(3)
while m <= 12:
    t = joint(m)
    if b[0] is None or t < b[0]: b = (t, m)
    m += mp.mpf('0.1')
d5 = joint(mp.mpf(5)) - b[0]
chk("P2 聯合輪廓 min 落 m≈7，Δχ²(m=5↔min) ≤ 2", abs(b[1]-7) <= 1 and d5 <= 2,
    f"min χ²={mp.nstr(b[0],6)} at m={mp.nstr(b[1],4)}；Δχ²(m=5)={mp.nstr(d5,4)}")

# P3 max |pull| at m=6 (48 points)
mm = mp.mpf(6); pl = []
for z, dm, sdm, dh, sdh in eb:
    zm = mp.mpf(str(z)); pl.append(float((DM(zm, mm)-dm)/sdm)); pl.append(float((DH(zm, mm)-dh)/sdh))
for z, o, s in desi:
    zm = mp.mpf(str(z)); pl.append(float((DM(zm, mm)-o)/s))
for z, H, sH in cc:
    pl.append(float((Hpred(z, mm)-H)/sH))
chk("P3 m=6：48 點 max|pull| < 2σ", max(abs(p) for p in pl) < 2,
    f"max|pull|={mp.nstr(max(abs(p) for p in pl),3)}（n={len(pl)}）")

# P4 per-dataset best m
def bestm(f):
    b = (None, None); m = mp.mpf(3)
    while m <= 30:
        t = f(m)
        if b[0] is None or t < b[0]: b = (t, m)
        m += mp.mpf('0.1')
    return b
be, bc, bd = bestm(ce), bestm(ccc), bestm(cd)
chk("P4 各集單獨最佳 m 之差 ≥ 2（無一可單獨定 m）",
    (max(be[1], bc[1], bd[1]) - min(be[1], bc[1], bd[1])) >= 2,
    f"eBOSS m={mp.nstr(be[1],3)}｜CC m={mp.nstr(bc[1],3)}｜DESI m={mp.nstr(bd[1],3)}")

# P5 chi2/dof and p at m=6
c6 = joint(mm); dof = len(pl) - 2
from mpmath import gammainc, gamma
p = gammainc(dof/2, c6/2)/gamma(dof/2)
chk("P5 聯合 χ²(48 點, m=6) 可接受：χ²/dof < 1 且 p > 0.1", c6/dof < 1 and p > 0.1,
    f"χ²={mp.nstr(c6,5)} dof={dof} χ²/dof={mp.nstr(c6/dof,3)} p={mp.nstr(p,4)}")

npass = sum(1 for _, o, _ in CH if o)
print(f"\nRESULT {npass}/{len(CH)} PASS")
out = {"date": "2026-12-31", "script": "scripts/16_r12_multiprobe.py",
       "overlap_pulls": [str(p) for p, _ in pulls],
       "joint_min_chi2": str(b[0]), "joint_min_m": str(b[1]), "dchi2_m5": str(d5),
       "best_m": {"eboss": str(be[1]), "cc": str(bc[1]), "desi": str(bd[1])},
       "chi2_m6": str(c6), "dof": dof, "p_m6": str(p),
       "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CH],
       "npass": npass, "ntotal": len(CH)}
with open("data/16_r12_multiprobe.json", "w") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("wrote data/16_r12_multiprobe.json")
