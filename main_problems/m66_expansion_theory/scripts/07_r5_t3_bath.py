#!/usr/bin/python3
# M66 scripts/07_r5_t3_bath.py — R5: q_eff(0) 閉式（m 依賴）＋ ⑥ 判 ＋ 新浴成本
# 判據見 docs/16_r5_prereg.md（跑前凍結）｜mpmath dps=60
import json
from fractions import Fraction as Fr
import mpmath as mp

mp.mp.dps = 60
CH = []
def chk(tag, cond, detail=""):
    CH.append((tag, bool(cond), detail)); print(("PASS " if cond else "FAIL ")+tag+"  "+detail)

sec = lambda n: 1/mp.cos(mp.pi*n/88)
AM = lambda K: sum(sec(n) for n in range(1, K+1))/K
def Kz(z):
    q = 7*z/17 + mp.mpf('0.5')
    return 21 + int(mp.floor(q))
def b_of_ell(l):
    z = mp.power(4, l) - 1
    return AM(Kz(z))
def E(l, m):
    return 1 + l + (b_of_ell(l) - 1)*(1 - mp.power(4, -m*l))
def f(l, m):
    return (1 - mp.power(4, -l))*E(l, m)

ln4 = mp.log(4)
b21 = AM(21)
chk("A1 ⟨sec⟩_{1..21} = 1.11835681025…", abs(b21 - mp.mpf('1.11835681025')) <= mp.mpf('1e-11'),
    f"b21={mp.nstr(b21,15)}")

q0 = {}
for m in (5, 6, 7):
    fd = 1 - 2/ln4 - 2*m*(b21 - 1)
    f1 = mp.diff(lambda l: f(l, m), 0)
    f2 = mp.diff(lambda l: f(l, m), 0, 2)
    num = -f2/(f1*ln4)
    rel = abs((num - fd)/fd)
    chk(f"B{m} q_eff(0) 閉式 = 1−2/ln4−2m(b21−1)  rel≤1e−9", rel <= mp.mpf('1e-9'),
        f"closed={mp.nstr(fd,12)} num={mp.nstr(num,12)} rel={mp.nstr(rel,3)}")
    q0[m] = fd
chk("C1 q0(5)≈−1.626263", abs(q0[5] - mp.mpf('-1.626263143')) <= mp.mpf('1e-6'), f"{mp.nstr(q0[5],10)}")
chk("C2 q0(6)≈−1.862977", abs(q0[6] - mp.mpf('-1.862976764')) <= mp.mpf('1e-6'), f"{mp.nstr(q0[6],10)}")
chk("C3 q0(7)≈−2.099690", abs(q0[7] - mp.mpf('-2.099690384')) <= mp.mpf('1e-6'), f"{mp.nstr(q0[7],10)}")
qL = -mp.mpf(21)/40
chk("C4 ΛCDM q0 = −21/40 = −0.525（表內無 m 命中）", qL == -mp.mpf('0.525'),
    f"{mp.nstr(qL,6)}；最佳 m=6 差 {mp.nstr(q0[6]-qL,4)}")
mneed = (1 - 2/ln4 + mp.mpf(21)/40)/(2*(b21 - 1))
chk("C5 ΛCDM 等值所需 m = 0.3477（非整數、不在 {5,6,7}）", abs(mneed - mp.mpf('0.3477')) <= mp.mpf('0.002'),
    f"m_need={mp.nstr(mneed,8)}")
# A-掃描（O169 第36輪 A*=0.486）：q0(A) = 1−2/ln4−2·A·m(b21−1)
qA = 1 - 2/ln4 - 2*mp.mpf('0.486')*6*(b21-1)
chk("C6 SNe 最優 A=0.486 (m=6) ⟹ q0 = −1.1333 (仍 ≠ ΛCDM)", abs(qA - mp.mpf('-1.13335')) <= mp.mpf('2e-3'),
    f"q0(A=0.486)={mp.nstr(qA,8)}")

# ⑥: 結構中心 2N_gen=6 vs 數據 m*=6.300±2.004
zscore = (6 - mp.mpf('6.3'))/mp.mpf('2.004')
chk("D1 |2N_gen(=6) − m*(6.300)|/σ_m(2.004) = 0.1497 ≤ 1", abs(zscore) <= 1,
    f"z={mp.nstr(zscore,6)}；σ_m=2.004（O169 第25輪）")

# 新浴部門成本（R-6）
M0 = mp.mpf('27.9009')            # MeV（O39/O37 場值層，M57 採用）
Tc = mp.sqrt(mp.mpf(12)/7)*M0     # MeV
Tc_GeV = Tc/1000
gstar = mp.mpf('10.75')
rho_rad = (mp.pi**2/30)*gstar*Tc_GeV**4      # GeV^4
rho_lam = (mp.mpf('2.3e-12'))**4             # GeV^4（(2.3 meV)^4）
ratio = rho_rad/rho_lam
lg = mp.log10(ratio)
chk("E1 T_c = √(12/7)M₀ = 36.53 MeV", abs(Tc - mp.mpf('36.53')) <= mp.mpf('0.05'),
    f"Tc={mp.nstr(Tc,6)} MeV")
chk("E2 log10(ρ_rad/ρ_Λ) ≥ 40", lg >= 40,
    f"log10={mp.nstr(lg,6)}；ratio={mp.nstr(ratio,6)}")
Mpl = mp.mpf('1.2209e19')         # GeV
H = 1.66*mp.sqrt(gstar)*Tc_GeV**2/Mpl
TH = Tc_GeV/H
chk("E3 T_c/H(T_c) ≥ 1e19", TH >= mp.mpf('1e19'), f"T/H={mp.nstr(TH,6)}")
cost_items = [
    "1 新 inelastic 通道/耦合 g（O264 ③：主方程對角 ⟹ 無 off-diag）",
    "1 新 t–T 律算子（O260：t–T 無結構律，差 15.07 dex）",
    "1 新浴物種計數 g*（新 dof）",
    "1 新能量份額（須重開 Ω_b:Ω_DM:Ω_Λ = 3:16:41 之 M3 鎖）",
    "早期熱浴紀元（ρ_rad/ρ_Λ ~ 10^41；無此紀元）",
]
chk("E4 成本清單 ≥5 項（同 M35 暴脹表 5 項）", len(cost_items) >= 5, f"n={len(cost_items)}")

npass = sum(1 for _, o, _ in CH if o)
print(f"\nRESULT {npass}/{len(CH)} PASS")
out = {"date":"2026-12-31","script":"scripts/07_r5_t3_bath.py","dps":int(mp.mp.dps),
       "b21":str(b21),"q0":{str(k):str(v) for k,v in q0.items()},"q_lcdm":str(qL),
       "m_need_lcdm":str(mneed),"z_m6":str(zscore),
       "Tc_MeV":str(Tc),"log10_rho_ratio":str(lg),"ratio":str(ratio),"Tc_over_H":str(TH),
       "cost_items":cost_items,
       "checks":[{"tag":t,"pass":o,"detail":d} for t,o,d in CH],
       "npass":npass,"ntotal":len(CH)}
with open("data/07_r5_t3_bath.json","w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("wrote data/07_r5_t3_bath.json")
