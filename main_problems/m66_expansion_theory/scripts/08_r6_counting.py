#!/usr/bin/python3
# M66 scripts/08_r6_counting.py — R6: ③ 均分 → counting measure 化歸（Fraction 精確 + mpmath）
# 判據見 docs/18_r6_prereg.md（跑前凍結）
import json
from fractions import Fraction as Fr
import mpmath as mp

mp.mp.dps = 60
CH = []
def chk(tag, cond, detail=""):
    CH.append((tag, bool(cond), detail)); print(("PASS " if cond else "FAIL ")+tag+"  "+detail)

L4, B, Ngen, Fproj, L6 = 7, 4, 3, 17, 18
ell_nyq = mp.log(L6)/mp.log(4)

# C1: z = 4^ℓ − 1 = N − 1
ok = True
for N in range(1, 19):
    l = mp.log(N)/mp.log(4)
    z = mp.power(4, l) - 1
    if abs(z - (N - 1)) > mp.mpf('1e-40'): ok = False
chk("C1 z = 4^ℓ−1 = N−1 (N=4^ℓ, N=1..18)", ok, "max dev ≤1e−40")

# C2: N_eff endpoints
neff = lambda z: Ngen + z/Fr(Fproj)
chk("C2 N_eff(0)=3, N_eff(17)=4, 單調",
    neff(Fr(0)) == 3 and neff(Fr(17)) == 4 and neff(Fr(1)) > neff(Fr(0)),
    f"N_eff(0)={neff(Fr(0))}, N_eff(17)={neff(Fr(17))}")

# C3: K(z)=21+floor(7z/17+1/2) ≡ round(L4·N_eff) on grid z=k/14
ok3 = True; bad = None
for k in range(0, 239):
    z = Fr(k, 14)
    q = 7*z/17 + Fr(1, 2)
    Kf = 21 + q.numerator // q.denominator
    r = L4*neff(z)          # = 21 + 7z/17
    qr = r + Fr(1, 2)
    Kr = qr.numerator // qr.denominator
    if Kf != Kr: ok3 = False; bad = (k, Kf, Kr)
chk("C3 K(z) = round(L4·N_eff(z)) 於 z=k/14 全 239 點精確", ok3, f"bad={bad}")

# C4: ℓ-線性替代階梯（與 z-線性對比；DESI 已排除 ℓ-線性，O169 第9輪 Δχ² 12.5）
dj = []
for j in range(1, 8):
    lj = (2*j-1)*ell_nyq/14
    zp = mp.power(4, lj) - 1
    zz = mp.mpf((2*j-1)*17)/14
    dj.append((j, float(zp), float(zz), float(zp-zz)))
mind = min(abs(d[3]) for d in dj)
chk("C4 ℓ-線性階梯 vs z-線性階梯：全 7 點 |Δz| > 0.05（分屬兩種律）", mind > mp.mpf('0.05'),
    "; ".join(f"j={j}: z'={a:.3f} vs z={b:.3f}" for j, a, b, _ in dj))

# C5: 計數詞：ΔN_eff = Δz/17；每階 ΔK=1 ↔ ΔN_eff=1/7
step_z = Fr(17, 7)
dN_eff_step = step_z/Fr(17)
chk("C5 ΔN_eff/階 = Δz/17 = 1/7；ΔK=1 ⟹ ΔN_eff = 1/L4 = 1/7",
    dN_eff_step == Fr(1, 7) and Fr(1, 7) == Fr(1, L4),
    f"Δz={step_z}, ΔN_eff={dN_eff_step}")

# 附：DESI tracer 之 N_eff
zs = {"BGS": 0.295, "LRG1": 0.51, "LRG2": 0.706, "LRG3": 0.93, "ELG2": 1.317, "QSO": 1.491, "LyA": 2.33}
rows = [(nm, z, float(3 + mp.mpf(str(z))/17)) for nm, z in zs.items()]
print("N_eff(tracers): " + ", ".join(f"{nm}:{v:.4f}" for nm, _, v in rows))

npass = sum(1 for _, o, _ in CH if o)
print(f"\nRESULT {npass}/{len(CH)} PASS")
out = {"date": "2026-12-31", "script": "scripts/08_r6_counting.py",
       "ell_nyq": str(ell_nyq),
       "l_linear_ladder": [{"j": j, "z_prime": a, "z_linear": b, "diff": c} for j, a, b, c in dj],
       "N_eff_tracers": [{"name": nm, "z": z, "N_eff": v} for nm, z, v in rows],
       "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CH],
       "npass": npass, "ntotal": len(CH)}
with open("data/08_r6_counting.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("wrote data/08_r6_counting.json")
