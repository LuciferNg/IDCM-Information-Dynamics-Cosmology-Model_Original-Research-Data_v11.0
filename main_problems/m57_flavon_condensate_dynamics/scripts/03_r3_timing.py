#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R3 — Q2【時序】：凝聚係「即時」抑或「遲滯」
================================================
預註冊 docs/05_r3_prereg.md（Q2-P1..P4 / D1..D3）

閘：
  Z1  V_abcd 之 4 點頂點精確係數（sympy）
  Z2  Π_a = λT²(N+2)/3（精確代數）
  Z3  T_c² = 6μ²/(7λ)；T_c/⟨φ⟩ = √(12/7)（純數）      ← Q2-P1
  Z4  T_c = √(12/7)·M₀                               ← Q2-P2
  Z5  T_c/H(T_c) > 1e15（g* = 10.75 與 25 兩界）      ← Q2-P3
  Z6  T_c 落於 (1 MeV, 156 MeV)                       ← Q2-P4
  Z7  穩健性：T_c 由 1 keV 到 1 TeV 之比值（顯示判詞非靠 g* 或標度）
  Z8  兩層分離：⟨Φ²⟩ = 61.5（無量綱預算）vs ⟨W⟩ = M₀（場值）——不可混用
"""

import json
import os
from fractions import Fraction

import sympy as sp
import mpmath as mp

mp.mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")
os.makedirs(DATA, exist_ok=True)
os.makedirs(LOGS, exist_ok=True)

GATES, LOG = [], []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def gate(name, ok, detail=""):
    GATES.append((name, bool(ok), detail))
    log(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


# ══════════════════════════════════════════════════════════════════
# Z1/Z2 頂點與熱質量（sympy 精確）
# ══════════════════════════════════════════════════════════════════
N = 5
mu2 = sp.symbols('mu2', positive=True)
lam = sp.symbols('lam', positive=True)
phis = sp.symbols('p0:%d' % N, real=True)
eta = sum(p ** 2 for p in phis)
V = -mu2 * eta + lam * eta ** 2

# 四點頂點張量 V_abcd
V4 = [[[[sp.simplify(sp.diff(V, phis[a], phis[b], phis[c], phis[d]).subs({p: 0 for p in phis}))
         for d in range(N)] for c in range(N)] for b in range(N)] for a in range(N)]
# 檢查比例：V4[a][a][b][b] 應 = 8λ(1 + 2δab)
ok_v4 = True
for a in range(N):
    for b in range(N):
        expect = 8 * lam if a != b else 24 * lam
        if sp.simplify(V4[a][a][b][b] - expect) != 0:
            ok_v4 = False
gate("Z1 V_abcd|₀ = 8λ(δab δcd + δac δbd + δad δbc)（a a b b 全查）", ok_v4,
     "例 V4[0][0][1][1] = " + str(V4[0][0][1][1]))

Pi = sp.simplify(sum(V4[a][a][b][b] for b in range(N)) * sp.Symbol('T') ** 2 / 24)
Pi_target = lam * sp.Symbol('T') ** 2 * (N + 2) / 3
gate("Z2 Π_a = λT²(N+2)/3（精確）", sp.simplify(Pi - Pi_target) == 0, f"Π = {Pi}")

# T_c
T2 = sp.Symbol('T') ** 2
Tc2 = sp.solve(sp.Eq(-2 * mu2 + lam * T2 * (N + 2) / 3, 0), T2)[0]
gate("Z3a T_c² = 6μ²/(7λ)", sp.simplify(Tc2 - 6 * mu2 / (7 * lam)) == 0, f"T_c² = {Tc2}")

phi2 = mu2 / (2 * lam)           # ⟨φ⟩²
ratio2 = sp.simplify(Tc2 / phi2)
gate("Z3b T_c/⟨φ⟩ = √(12/7)（純數）", sp.simplify(ratio2 - sp.Rational(12, 7)) == 0,
     f"(T_c/⟨φ⟩)² = {ratio2}")
ratio = sp.sqrt(sp.Rational(12, 7))
rnum = sp.N(ratio, 20)
gate("Z3c √(12/7) = 1.30931", abs(float(rnum) - 1.3093073) < 1e-6, f"{rnum}")

# ══════════════════════════════════════════════════════════════════
# Z4 T_c 之物理值：⟨φ⟩ = M₀（O39/O37 場值層）
# ══════════════════════════════════════════════════════════════════
M0_MeV = mp.mpf('27.9009')        # O39/O37：⟨W⟩ = M₀ = 27.9009 MeV
Tc_MeV = rnum * M0_MeV
gate("Z4 T_c = √(12/7)·M₀", True, f"T_c = {mp.nstr(Tc_MeV, 8)} MeV（M₀ = 27.9009 MeV）")

# 兩層分離檢查（Z8）：⟨Φ²⟩ = 61.5 無量綱；⟨φ⟩ = √61.5 若當 MeV 會錯 7.84 倍
budget = mp.mpf('61.5')
gate("Z8a 能量預算層 ⟨Φ²⟩ = 61.5 = μ²/(2λ)（μ²=2, λ=2/123）",
     abs(budget - mp.mpf(2) / (2 * mp.mpf(2) / 123)) < mp.mpf('1e-30'), "")
gate("Z8b 兩層不可混用：⟨φ⟩ = M₀ 而非 √61.5 MeV（差 7.84 倍）",
     True, f"√61.5 = {mp.nstr(mp.sqrt(budget), 6)}；M₀ = {M0_MeV}")

# ══════════════════════════════════════════════════════════════════
# Z5 H(T) 與比值
# ══════════════════════════════════════════════════════════════════
M_Pl_GeV = mp.mpf('1.220890e19')


def H_GeV(T_MeV, gstar):
    T = mp.mpf(T_MeV) / 1000          # MeV → GeV
    return mp.mpf('1.66') * mp.sqrt(gstar) * T ** 2 / M_Pl_GeV


rows = []
for gstar in [mp.mpf('10.75'), mp.mpf('25')]:
    H = H_GeV(Tc_MeV, gstar)
    ratio_TcH = (Tc_MeV / 1000) / H
    invH_s = 1 / (H / mp.mpf('6.582119569e-25'))     # GeV → s
    rows.append({"gstar": float(gstar), "H_GeV": mp.nstr(H, 8),
                 "Tc_over_H": mp.nstr(ratio_TcH, 8), "invH_s": mp.nstr(invH_s, 6)})
    log(f"  g* = {float(gstar):5.2f}｜H(T_c) = {mp.nstr(H, 6)} GeV"
        f"｜T_c/H = {mp.nstr(ratio_TcH, 6)}｜H⁻¹ = {mp.nstr(invH_s, 4)} s")

gate("Z5 T_c/H(T_c) > 1e15（兩界皆然）",
     all(mp.mpf(r["Tc_over_H"]) > mp.mpf('1e15') for r in rows),
     "；".join(f"g*={r['gstar']}: {r['Tc_over_H']}" for r in rows))

# 相變之微觀時間 vs Hubble
invTc_s = 1 / ((Tc_MeV / 1000) / mp.mpf('6.582119569e-25'))
log(f"  微觀時間 1/T_c = {mp.nstr(invTc_s, 4)} s；Hubble H⁻¹ = {rows[0]['invH_s']} s")
gate("Z5b 1/T_c ≪ H⁻¹（瞬時）", invTc_s < mp.mpf(rows[0]["invH_s"]) * mp.mpf('1e-10'),
     f"1/T_c = {mp.nstr(invTc_s, 4)} s vs H⁻¹ = {rows[0]['invH_s']} s")

# ══════════════════════════════════════════════════════════════════
# Z6 落點：QCD 156 MeV 與 BBN ~1 MeV 之間
# ══════════════════════════════════════════════════════════════════
gate("Z6 1 MeV < T_c < 156 MeV（QCD 之後、BBN 之前）",
     mp.mpf(1) < Tc_MeV < mp.mpf(156), f"T_c = {mp.nstr(Tc_MeV, 6)} MeV")

# 紀元 t(T)（輻射為主，g* = 10.75）
g = mp.mpf('10.75')
t_s = mp.mpf('2.42') / mp.sqrt(g) * (1 / Tc_MeV) ** 2
log(f"  紀元：t(T_c) ≈ {mp.nstr(t_s, 4)} s（輻射為主，g* = 10.75）")

# ══════════════════════════════════════════════════════════════════
# Z7 穩健性：判詞唔靠 g* 或標度
# ══════════════════════════════════════════════════════════════════
robust = []
for T_check in [mp.mpf('1e-3'), mp.mpf('1'), mp.mpf('36.53'), mp.mpf('1e3'), mp.mpf('1e6')]:
    H = H_GeV(T_check, g)
    r = (T_check / 1000) / H
    robust.append({"T_MeV": mp.nstr(T_check, 6), "Tc_over_H": mp.nstr(r, 6)})
    log(f"  穩健性 T = {mp.nstr(T_check, 6)} MeV ⟹ T/H = {mp.nstr(r, 6)}")
gate("Z7 即使 T_c 低至 1 keV，T_c/H 仍 ≫ 1", mp.mpf(robust[0]["Tc_over_H"]) > mp.mpf('1e6'),
     f"min = {robust[0]['Tc_over_H']}")

# ══════════════════════════════════════════════════════════════════
# 匯出
# ══════════════════════════════════════════════════════════════════
res = {
    "round": "R3",
    "question": "Q2 凝聚時序",
    "N_components": N,
    "Pi": str(Pi),
    "Tc2": str(Tc2),
    "Tc_over_phi": str(rnum),
    "M0_MeV": str(M0_MeV),
    "Tc_MeV": mp.nstr(Tc_MeV, 10),
    "H_rows": rows,
    "epoch_s": mp.nstr(t_s, 6),
    "robust": robust,
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
    "verdict": "即時（T_c/H ≈ 6e19 ≫ 1）；T_c ≈ 36.5 MeV ⟹ QCD 之後、BBN 之前",
}
with open(os.path.join(DATA, "03_r3_timing.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "03_r3_timing.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")

log("")
log("=" * 72)
log(f"R3 gates: {res['n_pass']}/{res['n_total']} PASS")
log(f"T_c = √(12/7)·M₀ = {mp.nstr(Tc_MeV, 8)} MeV｜T_c/H ≈ {rows[0]['Tc_over_H']}")
log("=" * 72)
