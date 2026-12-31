#!/usr/bin/python3
# M66 scripts/09_alt_pathways.py — ⑥ m 之數據需求敏感度：現有 vs 替代調查
# mpmath dps=60
import json
import mpmath as mp

mp.mp.dps = 60
sec = lambda n: 1/mp.cos(mp.pi*n/88)
b21 = sum(sec(n) for n in range(1, 22))/21
b28 = sum(sec(n) for n in range(1, 29))/28
ln4 = mp.log(4)

def E_of_z(z, m):
    l = mp.log(1+z)/ln4
    # K(z) staircase
    q = 7*z/17 + mp.mpf('0.5')
    K = 21 + int(mp.floor(q))
    b = sum(sec(n) for n in range(1, K+1))/K
    return 1 + l + (b-1)*(1 - mp.power(4, -m*l))

# sensitivity at low z
z0 = mp.mpf('0.295')
dEdm = mp.diff(lambda m: E_of_z(z0, m), 6)
rel = dEdm/E_of_z(z0,6)
print("∂E/∂m at z=0.295 (m=6):", mp.nstr(dEdm,6), " rel:", mp.nstr(rel*100,5), "% per unit m")

# needed sigma_E for sigma_m targets
for sm in (1.0, 0.5, 0.33):
    print(f"sigma_m={sm} needs sigma_E ~ {mp.nstr(sm*rel*100,4)}%")

# step at z=2.33 (K21 -> K22)
z2 = mp.mpf('2.33')
jd = E_of_z(z2, 6) - E_of_z(z2, 5)   # not the step; compute step directly:
def E_K(z, K, m=6):
    l = mp.log(1+z)/ln4
    b = sum(sec(n) for n in range(1, K+1))/K
    return 1 + l + (b-1)*(1 - mp.power(4, -m*l))
step = E_K(z2, 22) - E_K(z2, 21)
print("E step K21->22 at z=2.33 rel:", mp.nstr(step/E_K(z2,21)*100,4), "%")

# SN step significance: model step mag 0.0146 vs sigma 0.0915
print("SN: per-SN S/N for step:", mp.nstr(mp.mpf('0.0146')/mp.mpf('0.0915'),3))
print("N needed for 3 sigma:", mp.nstr((3*mp.mpf('0.0915')/mp.mpf('0.0140'))**2,4))

# DESI DR2 precision (from csv): BGS 0.075/7.942 ; Lya 0.531/38.988
print("BGS DV/rd rel:", mp.nstr(mp.mpf('0.075')/mp.mpf('7.942')*100,4), "%")
print("Lya DM/rd rel:", mp.nstr(mp.mpf('0.531')/mp.mpf('38.988')*100,4), "%")
print("QSO DM/rd rel:", mp.nstr(mp.mpf('0.760')/mp.mpf('30.512')*100,4), "%")

out = {"dEdm_rel_at_z0295": str(rel), "step_rel_at_z233": str(step/E_K(z2,21))}
with open("data/09_alt_pathways.json","w") as f:
    json.dump(out, f, indent=1)
