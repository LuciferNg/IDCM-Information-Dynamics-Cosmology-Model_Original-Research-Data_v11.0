#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/00 — 重現閘（reproduction gate）

目的：把本輪一切下游計算所依賴之結構量與錨量，逐項以高精度獨立重算，
      並與 corpus 已註冊值對齊。任何一項 FAIL ⟹ 本輪不准開推。

紀律：mpmath dps=60；整數用 int/Fraction；禁浮點湊合。
"""
import json, os, sys
from fractions import Fraction as Fr
from math import comb, gcd
import mpmath as mp

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

P = []
F = []


def chk(tag, cond, detail=""):
    (P if cond else F).append((tag, detail))
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


def rel(a, b):
    def mpf(x):
        if isinstance(x, Fr):
            return mp.mpf(x.numerator) / mp.mpf(x.denominator)
        return mp.mpf(x)
    return abs(mpf(a) - mpf(b)) / abs(mpf(b))


# ── 1. 鏈譜（88-cycle Laplacian）────────────────────────────────
gamma = [4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(0, 89)]

chk("1.1 γ₁ = 0.005095770779492917", rel(gamma[1], "0.005095770779492917") < mp.mpf("1e-15"),
    f"γ₁={mp.nstr(gamma[1],20)}")
chk("1.2 γ₂₂ = 2", rel(gamma[22], 2) < mp.mpf("1e-50"), f"γ₂₂={mp.nstr(gamma[22],20)}")
chk("1.3 γ₄₄ = 4", rel(gamma[44], 4) < mp.mpf("1e-50"), f"γ₄₄={mp.nstr(gamma[44],20)}")
chk("1.4 γ₀ = γ₈₈ = 0", gamma[0] == 0 and abs(gamma[88]) < mp.mpf("1e-55"), "")

viol = [n for n in range(1, 44) if rel(gamma[n] + gamma[44 - n], 4) > mp.mpf("1e-55")]
chk("1.5 鏡射律 γ_n+γ_{44−n}=4 (n=1..43)", len(viol) == 0, f"violations={len(viol)}/43")

S1 = sum(gamma[1:45])
chk("1.6 Σγ(1..44) = 90 EXACT", rel(S1, 90) < mp.mpf("1e-50"), f"Σ={mp.nstr(S1,25)}")
S2 = sum(g ** 2 for g in gamma[1:45])
chk("1.7 Σγ²(1..44) = 272 EXACT", rel(S2, 272) < mp.mpf("1e-50"), f"Σγ²={mp.nstr(S2,25)}")

# ── 2. 精確乘積（M25 已閉）──────────────────────────────────────
pr43 = mp.mpf(1)
for n in range(1, 44):
    pr43 *= gamma[n]
pr44 = pr43 * gamma[44]
pr87 = pr44
for n in range(45, 88):
    pr87 *= gamma[n]
chk("2.1 Π_{1..43} γ = N_d = 44", rel(pr43, 44) < mp.mpf("1e-45"), f"π={mp.nstr(pr43,20)}")
chk("2.2 Π_{1..44} γ = 4N_d = 176", rel(pr44, 176) < mp.mpf("1e-45"), f"π={mp.nstr(pr44,20)}")
chk("2.3 Π_{1..87} γ = N² = 7744", rel(pr87, 7744) < mp.mpf("1e-40"), f"π={mp.nstr(pr87,20)}")

# ── 3. 矩閉式（M25）：S₄₄(k) = 4^k/2 + 44·C(2k,k) ───────────────
def S44_exact(k):
    return Fr(4) ** k / 2 + 44 * comb(2 * k, k)


bad = []
for k in range(1, 9):
    direct = sum(g ** k for g in gamma[1:45])
    if rel(direct, S44_exact(k)) > mp.mpf("1e-40"):
        bad.append(k)
chk("3.1 矩閉式 k=1..8 對直接和（dps60）", len(bad) == 0, f"bad={bad}")
chk("3.2 S₄₄ 閉式為整數（k=1..87）",
    all(S44_exact(k).denominator == 1 for k in range(1, 88)), "")

# ── 4. Galois 軌（gcd(n,88)；M6 docs/10）─────────────────────────
orbits = {}
for n in range(1, 45):
    orbits.setdefault(gcd(n, 88), []).append(n)
sizes = {g: len(v) for g, v in sorted(orbits.items())}
chk("4.1 Galois 軌 = {1,2,4,8,11,22,44}", sorted(sizes) == [1, 2, 4, 8, 11, 22, 44], f"{sizes}")
chk("4.2 軌大小 20/10/5/5/2/1/1 合 44",
    [sizes[g] for g in (1, 2, 4, 8, 11, 22, 44)] == [20, 10, 5, 5, 2, 1, 1]
    and sum(sizes.values()) == 44, f"total={sum(sizes.values())}")

# ── 5. 錨量（O212 錨鏈；唯一測量）─────────────────────────────
M_Pl = mp.mpf("1.22089012821e19")      # GeV
M0 = mp.mpf("0.027900915")             # GeV
hb = mp.mpf("6.582119569e-25")         # GeV·s
tPl = mp.mpf("5.391247e-44")           # s
w = mp.mpf("2.352481687e-18")          # rad/s
YR = mp.mpf("3.15576e7")
GYR = YR * mp.mpf("1e9")

hbar_w = hb * w
N_O38 = M0 / hbar_w
mu = M0 / M_Pl
N_IDCM = 1 / (tPl * w)
tau = 1 / w
T_ring = 2 * mp.pi / w
t_true = 131 * T_ring + tau

chk("5.1 ħω_ring = 1.5484316e−39 MeV", rel(hbar_w, mp.mpf("1.5484316e-42")) < mp.mpf("1e-6"),
    f"ħω={mp.nstr(hbar_w,12)} GeV")
chk("5.2 N_O38 = 1.80188233461e40（corpus）", rel(N_O38, mp.mpf("1.80188233461e40")) < mp.mpf("1e-9"),
    f"N_O38={mp.nstr(N_O38,15)} dev={mp.nstr(rel(N_O38,'1.80188233461e40'),4)}")
chk("5.3 M_Pl/M₀ = 4.37580677268e20", rel(M_Pl / M0, mp.mpf("4.37580677268e20")) < mp.mpf("1e-11"),
    f"={mp.nstr(M_Pl/M0,15)}")
chk("5.4 N_IDCM = 1/(t_Pl ω) ≈ 7.88469e60", rel(N_IDCM, mp.mpf("7.88468892759907e60")) < mp.mpf("1e-6"),
    f"N_IDCM={mp.nstr(N_IDCM,15)} dev={mp.nstr(rel(N_IDCM,'7.88468892759907e60'),4)}")
M_Pl_def = hb / tPl                     # 恆等：M_Pl ≡ ħ/t_Pl（t_Pl 之定義）
chk("5.5a M_Pl(NIST) ≡ ħ/t_Pl（輸入一致，2 位級）", rel(M_Pl_def, M_Pl) < mp.mpf("1e-6"),
    f"ħ/t_Pl={mp.nstr(M_Pl_def,15)} GeV vs M_Pl={mp.nstr(M_Pl,15)} dev={mp.nstr(rel(M_Pl_def,M_Pl),3)}")
chk("5.5b 錨恆等 N_O38/N_IDCM ≡ M₀/(ħ/t_Pl) = μ EXACT（恆等層）",
    rel(N_O38 / N_IDCM, M0 / M_Pl_def) < mp.mpf("1e-45"),
    f"N_O38/N_IDCM={mp.nstr(N_O38/N_IDCM,20)} vs μ_def={mp.nstr(M0/M_Pl_def,20)}")
chk("5.6 τ = 1/ω_ring = 13.470 Gyr", rel(tau / GYR, mp.mpf("13.470")) < mp.mpf("1e-4"),
    f"τ={mp.nstr(tau/GYR,12)} Gyr")
chk("5.7 T_ring = 2π/ω = 84.635 Gyr（corpus 84.637）",
    rel(T_ring / GYR, mp.mpf("84.637")) < mp.mpf("1e-4"), f"T_ring={mp.nstr(T_ring/GYR,12)} Gyr")
chk("5.8 t_true = 131·T_ring + τ = 11100.64 Gyr",
    rel(t_true / GYR, mp.mpf("11100.64")) < mp.mpf("1e-6"), f"t_true={mp.nstr(t_true/GYR,12)} Gyr")

# ── 6. 真空能（O62/O86）─────────────────────────────────────────
V_Lam = mp.mpf("283.0821")
Lam_eff = 8 * mp.pi * M_Pl ** 2 * mp.exp(-V_Lam)
rho14 = M_Pl * mp.exp(-V_Lam / 4)
chk("6.1 Λ_eff = 8πM_Pl²e^{−V_Λ} = 4.2914e−84 GeV²",
    rel(Lam_eff, mp.mpf("4.2913e-84")) < mp.mpf("1e-3"), f"Λ_eff={mp.nstr(Lam_eff,12)}")
chk("6.2 ρ_Λ^{1/4} = 2.246 meV",
    rel(rho14 * mp.mpf("1e12"), mp.mpf("2.246")) < mp.mpf("2e-3"),
    f"ρ^¼={mp.nstr(rho14*mp.mpf('1e12'),8)} meV")

out = {
    "dps": mp.mp.dps,
    "pass": len(P), "fail": len(F),
    "gamma1": mp.nstr(gamma[1], 25), "sum_gamma": mp.nstr(S1, 25), "sum_gamma2": mp.nstr(S2, 25),
    "prod_1_43": mp.nstr(pr43, 25), "prod_1_44": mp.nstr(pr44, 25), "prod_1_87": mp.nstr(pr87, 25),
    "M_Pl_GeV": mp.nstr(M_Pl, 20), "M0_GeV": mp.nstr(M0, 20), "hbar_GeVs": mp.nstr(hb, 20),
    "t_Pl_s": mp.nstr(tPl, 20), "omega_ring": mp.nstr(w, 20),
    "hbar_omega_GeV": mp.nstr(hbar_w, 25),
    "N_O38": mp.nstr(N_O38, 25), "mu": mp.nstr(mu, 25), "N_IDCM": mp.nstr(N_IDCM, 25),
    "tau_Gyr": mp.nstr(tau / GYR, 20), "T_ring_Gyr": mp.nstr(T_ring / GYR, 20),
    "t_true_Gyr": mp.nstr(t_true / GYR, 20), "t_true_times_omega": mp.nstr(t_true * w, 20),
    "V_Lambda": mp.nstr(V_Lam, 20), "Lambda_eff_GeV2": mp.nstr(Lam_eff, 25),
    "rho14_eV": mp.nstr(rho14 * mp.mpf("1e9"), 20),
    "orbits": {str(k): v for k, v in orbits.items()},
    "failed": [t for t, _ in F],
}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "00_reproduction_gate.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print(f"\n=== M30/00 重現閘：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
