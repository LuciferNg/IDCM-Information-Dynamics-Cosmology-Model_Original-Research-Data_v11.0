#!/usr/bin/python3
# M66 scripts/15_r11_w1_and_altdata.py — R11: (A) w=1 基底無關性；(B) 非 DESI 獨立數據
# 判據見 docs/36_r11_prereg.md
import json
import numpy as np
import mpmath as mp

mp.mp.dps = 40
CH = []
def chk(tag, cond, detail=""):
    CH.append((tag, bool(cond), detail)); print(("PASS " if cond else "FAIL ")+tag+"  "+detail)

# ---------- Part A: w=1 ⟺ basis-independence ----------
rng = np.random.default_rng(42)
K = 6
A = rng.normal(size=(K, K)) + 1j*rng.normal(size=(K, K))
O = (A + A.conj().T)/2
A2 = rng.normal(size=(K, K)) + 1j*rng.normal(size=(K, K))
Q, _ = np.linalg.qr(A2)
U = Q
OU = U @ O @ U.conj().T
tr = np.trace(O).real
F1 = np.real(np.mean(np.diag(OU)))
chk("A1 w=1：F₁(UOU†) = Tr(O)/K（任何酉基底同值）", abs(F1 - tr/K) < 1e-12,
    f"F1={F1:.12f} Tr/K={tr/K:.12f} diff={abs(F1-tr/K):.2e}")

w = rng.uniform(0.5, 1.5, size=K); w[0] += 2.0
Fw_O = np.real(np.sum(w*np.diag(O)))
Fw_OU = np.real(np.sum(w*np.diag(OU)))
devs = []
for _ in range(20):
    B = rng.normal(size=(K, K)) + 1j*rng.normal(size=(K, K))
    Qq, _ = np.linalg.qr(B)
    OU2 = Qq @ O @ Qq.conj().T
    devs.append(abs(np.real(np.sum(w*np.diag(OU2))) - Fw_O))
chk("A2 非均勻 w ⟹ 不基底無關（max dev ≥1e−2）", max(devs) >= 1e-2,
    f"max|ΔF|={max(devs):.4f}；F_w(O)={Fw_O:.4f} F_w(UOU†)={Fw_OU:.4f}")

# A3: permutation-invariance constraints rank K−1 ⟹ dim 1
M = []
for i in range(K):
    for j in range(i+1, K):
        c = np.zeros(K); c[i] = 1; c[j] = -1; M.append(c)
M = np.array(M)
rk = np.linalg.matrix_rank(M)
chk("A3 不變權重空間維數 = 1（置換約束秩 K−1）", rk == K-1, f"rank={rk}, K−1={K-1}, dim={K-rk}")

# ---------- Part B: non-DESI data ----------
sec = lambda n: 1/mp.cos(mp.pi*n/88)
ln4 = mp.log(4)
R = mp.mpf('4129.94'); rd = mp.mpf('147.088303'); Rr = R/rd
c_light = mp.mpf('299792.458')

def bK(z):
    Kk = 21 + int(mp.floor(7*z/17 + mp.mpf('0.5')))
    return sum(sec(n) for n in range(1, Kk+1))/Kk

def E(l, m, z):
    b = bK(z); return 1 + l + (b-1)*(1 - mp.power(4, -m*l))

def Ep(l, m, z):
    b = bK(z); return 1 + (b-1)*m*ln4*mp.power(4, -m*l)

def DM(z, m):
    zm = mp.mpf(str(z)); l = mp.log(1+zm)/ln4
    return Rr*(1 - mp.power(4, -l))*E(l, m, zm)

def DH(z, m):  # = D_H/r_d = c/(H r_d) = dD_M/dz / r_d
    zm = mp.mpf(str(z)); l = mp.log(1+zm)/ln4
    return Rr/((1+zm)*ln4)*(ln4*mp.power(4, -l)*E(l, m, zm) + (1-mp.power(4, -l))*Ep(l, m, zm))

# eBOSS DR16 BAO-only (arXiv:2007.08991 Table 2, BAO-only rows)
eb = [(0.38, 10.23, 0.17, 25.00, 0.76), (0.51, 13.36, 0.21, 22.33, 0.58),
      (0.70, 17.86, 0.33, 19.33, 0.53), (1.48, 30.69, 0.80, 13.26, 0.55),
      (2.33, 37.6, 1.9, 8.93, 0.28)]
# Cosmic chronometers (Moresco+2022 Table CC1, 32 pts)
cc = [(0.07, 69.0, 19.6), (0.09, 69, 12), (0.12, 68.6, 26.2), (0.17, 83, 8), (0.179, 75, 4),
      (0.199, 75, 5), (0.20, 72.9, 29.6), (0.27, 77, 14), (0.28, 88.8, 36.6), (0.352, 83, 14),
      (0.38, 83, 13.5), (0.4, 95, 17), (0.4004, 77, 10.2), (0.425, 87.1, 11.2), (0.445, 92.8, 12.9),
      (0.47, 89.0, 49.6), (0.4783, 80.9, 9), (0.48, 97, 62), (0.593, 104, 13), (0.68, 92, 8),
      (0.75, 98.8, 33.6), (0.781, 105, 12), (0.875, 125, 17), (0.88, 90, 40), (0.9, 117, 23),
      (1.037, 154, 20), (1.3, 168, 17), (1.363, 160, 33.6), (1.43, 177, 18), (1.53, 140, 14),
      (1.75, 202, 40), (1.965, 186.5, 50.4)]

def chi_eb(m):
    c = 0
    for z, dm, sdm, dh, sdh in eb:
        zm = mp.mpf(str(z))
        c += ((DM(zm, m)-dm)/sdm)**2 + ((DH(zm, m)-dh)/sdh)**2
    return c

def chi_cc(m):
    c = 0
    for z, H, sH in cc:
        zm = mp.mpf(str(z)); l = mp.log(1+zm)/ln4
        dDdln = ln4*mp.power(4, -l)*E(l, m, zm) + (1-mp.power(4, -l))*Ep(l, m, zm)
        dDdz = R/((1+zm)*ln4)*dDdln
        c += ((c_light/dDdz - H)/sH)**2
    return c

# DESI DR2 BAO 6 pts (from scripts/12 data)
desi = [(0.510, 13.588, 0.167), (0.706, 17.351, 0.177), (0.934, 21.576, 0.152),
        (1.321, 27.601, 0.318), (1.484, 30.512, 0.760), (2.330, 38.988, 0.531)]
def chi_desi(m):
    c = 0
    for z, obs, sig in desi:
        zm = mp.mpf(str(z))
        c += ((DM(zm, m)-obs)/sig)**2
    return c

ceb = {m: chi_eb(m) for m in (5, 6, 7)}
ccc = {m: chi_cc(m) for m in (5, 6, 7)}
cd = {m: chi_desi(m) for m in (5, 6, 7)}
for m in (5, 6, 7):
    print(f"  m={m}: eBOSS={mp.nstr(ceb[m],6)}  CC={mp.nstr(ccc[m],6)}  DESI={mp.nstr(cd[m],6)}  joint={mp.nstr(ceb[m]+ccc[m]+cd[m],6)}")
chk("B3 eBOSS (10 pts, dof 10)：χ² 全 <16 ⟹ 可接受", all(ceb[m] < 16 for m in (5, 6, 7)),
    "/".join(mp.nstr(ceb[m], 5) for m in (5, 6, 7)))
chk("B3 CC (32 pts)：χ² < 40 ⟹ 可接受", all(ccc[m] < 40 for m in (5, 6, 7)),
    "/".join(mp.nstr(ccc[m], 5) for m in (5, 6, 7)))
ceb_inf = chi_eb(30); ccc_inf = chi_cc(30)
chk("B4 affine 極限（m=30）χ² > 有限 m（eBOSS、CC 偏好細 m）",
    ceb_inf > ceb[5] and ccc_inf > ccc[5],
    f"eBOSS {mp.nstr(ceb_inf,5)}（vs m=5 {mp.nstr(ceb[5],5)}）；CC {mp.nstr(ccc_inf,5)}（vs {mp.nstr(ccc[5],5)}）")

joint = {m: ceb[m]+ccc[m]+cd[m] for m in (5, 6, 7)}
best = min(joint, key=lambda k: joint[k])
spread = max(joint.values()) - min(joint.values())
chk("B5 聯合 48 點：m 不可判（Δχ² ≤ 2）", spread <= 2,
    "joint(5,6,7)=" + "/".join(mp.nstr(joint[m], 5) for m in (5, 6, 7)) + f"；best m={best}")

npass = sum(1 for _, o, _ in CH if o)
print(f"\nRESULT {npass}/{len(CH)} PASS")
out = {"date": "2026-12-31", "script": "scripts/15_r11_w1_and_altdata.py",
       "eboss_chi2": {str(m): str(ceb[m]) for m in (5, 6, 7)},
       "cc_chi2": {str(m): str(ccc[m]) for m in (5, 6, 7)},
       "desi_chi2": {str(m): str(cd[m]) for m in (5, 6, 7)},
       "joint_chi2": {str(m): str(joint[m]) for m in (5, 6, 7)},
       "eboss_affine_m30": str(ceb_inf), "cc_affine_m30": str(ccc_inf),
       "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CH],
       "npass": npass, "ntotal": len(CH)}
with open("data/15_r11_w1_and_altdata.json", "w") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
print("wrote data/15_r11_w1_and_altdata.json")
