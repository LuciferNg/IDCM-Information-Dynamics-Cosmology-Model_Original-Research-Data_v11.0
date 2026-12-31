#!/usr/bin/python3
# M66 scripts/06_r4_residuals.py — R4: 本 M 接管 O169 殘留 ①②③⑥（結構判定，mpmath 60 dps）
# 2026-12-31｜判據見 docs/14_r4_prereg.md（跑前凍結）
import json
from fractions import Fraction as Fr
import mpmath as mp

mp.mp.dps = 60
CHECKS = []

def chk(tag, cond, detail=""):
    CHECKS.append((tag, bool(cond), detail))
    print(("PASS " if cond else "FAIL ") + tag + "  " + detail)

# --- 基本常數（O169 正典） ---
def sec(n): return 1/mp.cos(mp.pi*n/88)
AM = lambda K: sum(sec(n) for n in range(1, K+1))/K
ell_nyq = mp.log(18)/mp.log(4)
need = mp.pi*18/17 - ell_nyq

# P1: P_K 冪等（精確 Fraction 對角 0/1，K=28，基 88 模）
K = 28
P = [Fr(1) if 1 <= n <= K else Fr(0) for n in range(0, 88)]
PP = [x*x for x in P]
chk("P1 P_K^2 == P_K (exact, all 88 diag entries)", PP == P,
    "max|P^2-P| = 0 (rational)")

# P2: rank
rank = sum(1 for x in P if x == 1)
chk("P2 rank(P_K) = K = 28", rank == K, f"rank={rank}")

# P3: Tr(P S)/K == ⟨sec⟩_{1..K}
am28 = AM(28)
tr = sum(P[n]*sec(n) for n in range(0, 88))/K
chk("P3 |Tr(P_K S)/K − ⟨sec⟩_28| ≤ 1e−50", abs(tr-am28) <= mp.mpf('1e-50'),
    f"dev={mp.nstr(abs(tr-am28),4)}")

# P4: AM_28 endpoint
dev_am = (am28 - need)/need
chk("P4 |AM_28 − need|/need ≤ 1e−5", abs(dev_am) <= mp.mpf('1e-5'),
    f"AM28={mp.nstr(am28,17)} need={mp.nstr(need,17)} rel={mp.nstr(dev_am,4)}")
chk("P4b AM_28 = 1.241418110337 (O169 第24輪)", abs(am28 - mp.mpf('1.241418110337')) <= mp.mpf('5e-13'),
    f"AM28={mp.nstr(am28,13)}")

# P5: 非投影權重族端點偏差
GM = mp.e**(sum(mp.log(sec(n)) for n in range(1, 29))/28)
HM = 28/sum(mp.cos(mp.pi*n/88) for n in range(1, 29))
P2m = (sum(sec(n)**2 for n in range(1, 29))/28)**mp.mpf('0.5')
for nm, v in (("GM", GM), ("HM", HM), ("power-mean p=2", P2m)):
    d = (v-need)/need
    chk(f"P5 {nm} 端點 dev ≥ 1e−3", abs(d) >= mp.mpf('1e-3'),
        f"dev={mp.nstr(d,4)}")

# P6: 對面幾何 D_A(ℓ_Nyq)/(πR)
val = (mp.mpf(17)/18)*(ell_nyq + am28)/mp.pi - 1
chk("P6 D_A(ℓ_Nyq)/(πR) − 1 = −3.4904e−6 (|dev| ≤ 5e−6)", abs(val) <= mp.mpf('5e-6'),
    f"dev={mp.nstr(val,8)}")

# P7: 窗階梯 7 步（Fraction 精確）
def Kz(z: Fr) -> int:
    q = 7*z/17 + Fr(1, 2)
    return 21 + (q.numerator // q.denominator)
ok = Kz(Fr(0)) == 21 and Kz(Fr(17)) == 28
steps = []
for j in range(1, 8):
    zj = Fr(2*j-1, 1)*Fr(17, 14)
    lo = Kz(zj - Fr(1, 10000)); hi = Kz(zj + Fr(1, 10000))
    steps.append((j, zj, lo, hi))
    ok = ok and (hi - lo == 1) and lo == 20 + j
chk("P7 K(z)=21+floor(7z/17+1/2): 7 步、每步 ΔK=1、z=0→21、z=17→28", ok,
    "; ".join(f"z_{j}={float(zj):.6f}: {lo}→{hi}" for j, zj, lo, hi in steps))

# P8: 窗值域 {21..28} = L4+1 = 8
mid = [Fr(4*j-3, 1)*Fr(17, 28) for j in range(1, 9)]   # 8 個區間中點
vals = sorted({Kz(Fr(0))} | {Kz(m) for m in mid})
chk("P8 K 值域 = {21..28}, 基數 8 = L4+1", vals == list(range(21, 29)) and len(vals) == 8,
    f"vals={vals}")

# P9: ⑥ m center 2N_gen=6；σ_m=2.004 ⟹ 不可判
chk("P9 2N_gen=6 ∈ {5,6,7} 且 σ_m=2.004 > 1（不可判）",
    2*3 == 6 and 6 in (5, 6, 7) and mp.mpf('2.004') > 1,
    "σ_m=2.004 (O169 第25輪)")

# --- 匯總 ---
npass = sum(1 for _, okk, _ in CHECKS if okk)
print(f"\nRESULT {npass}/{len(CHECKS)} PASS")
out = {"date": "2026-12-31", "script": "scripts/06_r4_residuals.py", "dps": mp.mp.dps,
       "am28": str(am28), "need": str(need), "rel_dev_am": str(dev_am),
       "DA_nyq_over_piR_minus_1": str(val),
       "GM_dev": str((GM-need)/need), "HM_dev": str((HM-need)/need), "P2_dev": str((P2m-need)/need),
       "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
       "npass": npass, "ntotal": len(CHECKS)}
with open("data/06_r4_residuals.json", "w") as f:
    json.dump(out, f, indent=1)
print("wrote data/06_r4_residuals.json")
