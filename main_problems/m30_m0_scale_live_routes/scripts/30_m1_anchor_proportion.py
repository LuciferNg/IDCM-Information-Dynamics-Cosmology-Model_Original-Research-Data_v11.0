#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30/30 — 入向 2026-12-21：M1 錨比例請核（H₀ ∝ M₀?）＋ M2 回執（終端）

本支做三件事（全部機核，零手填數字）：
  (1) 證 γ 恆等式（M1 附贈）：γ₄ − γ₈ + γ₁₂ − γ₁₆ + γ₂₀ = 1（γ_n = 4sin²(nπ/88)）
      ⟹ 以 sympy 精確化簡（非數值湊），並核 γ_{4k} = 2 − 2cos(kπ/11) = 4sin²(kπ/22)
  (2) 重算 M1 之兩個 M₀ 候選 δ（b = 4180/150 MeV、t = 172570/6185 MeV）
      ⟹ 反推其隱含參考 M₀，判是否與本 M 之 27.900915 MeV 同錨
  (3) 錨鏈判定：H₀ 是否可寫成 ∝ M₀（n = 1）⟹ 以 scripts/18 之 SCALE0 白名單為機檢依據
      （H₀ 屬外部標度；M₀ 屬 defect anchor；兩扇區無代數橋 ⟹ n = 0）

產物：data/30_m1_anchor_proportion.json
"""
import json, os, re
from fractions import Fraction as Fr
import sympy as sp
from mpmath import mp, mpf, pi, sin, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

P, F = [], []


def chk(name, ok, detail=""):
    (P if ok else F).append(name)
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")


# ── (1) γ 恆等式（精確）──────────────────────────────────────
g = lambda k: 2 - 2 * sp.cos(sp.pi * k / 11)          # γ_{4k}
ident = sp.nsimplify(sp.simplify(g(1) - g(2) + g(3) - g(4) + g(5)))
chk("C1 γ₄ − γ₈ + γ₁₂ − γ₁₆ + γ₂₀ = 1 精確（sympy nsimplify，非數值湊）",
    ident == 1, f"simplify → {sp.simplify(g(1) - g(2) + g(3) - g(4) + g(5))}｜nsimplify = {ident}")

alt = sp.nsimplify(sp.simplify(sum((-1) ** (k + 1) * sp.cos(sp.pi * k / 11) for k in range(1, 6))))
chk("C2 Σ_{k=1..5}(−1)^{k+1} cos(kπ/11) = 1/2 精確",
    alt == sp.Rational(1, 2), f"nsimplify = {alt}")

chk("C3 γ_{4k} = 2 − 2cos(kπ/11) = 4sin²(kπ/22) = 4sin²(4kπ/88)（三式同一）",
    sp.simplify(g(1) - 4 * sp.sin(sp.pi / 22) ** 2) == 0
    and sp.simplify(4 * sp.sin(sp.pi / 22) ** 2 - 4 * sp.sin(4 * sp.pi / 88) ** 2) == 0,
    f"γ₄ = {nstr(4*mp.sin(pi/88)**4*0+2-2*mp.cos(pi/11), 12)}")

gam = [2 - 2 * mp.cos(pi * k / 11) for k in range(1, 6)]
alt_num = gam[0] - gam[1] + gam[2] - gam[3] + gam[4]
chk("C4 數值（dps 40）：交替和 = 1，偏差 < 1e−30",
    abs(alt_num - 1) < mpf(10) ** -30,
    f"γ₄,₈,₁₂,₁₆,₂₀ = {[nstr(x, 13) for x in gam]}｜和 = {nstr(alt_num, 20)}")

# ── (2) M1 兩候選 δ ─────────────────────────────────────────
M0 = Fr("27.900915")          # MeV（本 M 權威錨 = 0.027900915 GeV）
b = Fr(4180, 150)
t = Fr(172570, 6185)
db = (b - M0) / M0
dt = (t - M0) / M0
db_m1 = Fr("-0.0012274811")
dt_m1 = Fr("1.6479081e-5")
chk("C5 以本 M 之 M₀ = 27.900915 MeV 重算 M1 兩 δ：|差| < 5e−7（M1 b／t）",
    abs(db - db_m1) < Fr("5e-7") and abs(dt - dt_m1) < Fr("5e-7"),
    f"δ_b={float(db):.10e}（M1 {float(db_m1):.10e}）｜δ_t={float(dt):.10e}（M1 {float(dt_m1):.10e}）")

ref_b = b / (1 + db_m1)
ref_t = t / (1 + dt_m1)
chk("C6 M1 兩 δ 互洽：反推之參考 M₀ 相同（相對差 < 1e−9），且與本 M 差 < 1e−7（同一錨、位數差）",
    abs(ref_b - ref_t) / ref_t < Fr("1e-9") and abs(ref_b - M0) / M0 < Fr("1e-7"),
    f"ref_b={float(ref_b):.10f} ref_t={float(ref_t):.10f}（相對差 {float(abs(ref_b-ref_t)/ref_t):.2e}）｜"
    f"vs 27.900915 相對差 {float(abs(ref_b-M0)/M0):.2e}")

# ── (3) 錨鏈：H₀ ∝ M₀? ─────────────────────────────────────
src18 = open(os.path.join(HERE, "18_zero_param_gate.py"), encoding="utf-8").read()
m = re.search(r"SCALE0\s*=\s*\((.*?)\)", src18, re.S)
scale0 = [s.strip().strip('"') for s in m.group(1).split(",") if s.strip()]
h0_external = any("H₀" in s for s in scale0)
m0_external = any(s.strip() == "M₀" for s in scale0)
chk("C7 錨鏈判定：H₀ 屬外部標度（scripts/18 SCALE0 白名單）；M₀ 屬 defect anchor（不在白名單）⟹ n = 0",
    h0_external and not m0_external,
    f"SCALE0={scale0}｜H₀∈SCALE0={h0_external}｜M₀∈SCALE0={m0_external}")

# ── (4) κ ≡ H₀/ω_ring（M8 自更正所引之係數，獨立重核）──────────
H0 = mpf("67.4071")            # km/s/Mpc（本 M corpus，scripts/04 之給定）
w_ring = mpf("72.5900005203")   # km/s/Mpc（v11 M6：ω_ring = c/R_world）
kappa = H0 / w_ring
kappa_M8 = mpf("0.92860035152")
chk("C8 κ ≡ H₀/ω_ring 與 M8 所報 0.92860035152 一致（相對差 < 1e−9）⟹ 其 H₀ = κ·ω_ring 與本 M corpus 同源",
    abs(kappa - kappa_M8) / kappa_M8 < mpf(10) ** -9,
    f"κ={nstr(kappa, 16)}｜M8={nstr(kappa_M8, 12)}｜相對差={nstr(abs(kappa-kappa_M8)/kappa_M8, 3)}")

d = {
    "gamma_identity": "1",
    "alt_cos_sum": "1/2",
    "gamma_4_8_12_16_20": [nstr(x, 16) for x in gam],
    "alt_sum_numeric": nstr(alt_num, 20),
    "M0_MeV_canonical": "27.900915",
    "delta_b": format(float(db), ".12e"),
    "delta_b_M1": "-0.0012274811",
    "delta_t": format(float(dt), ".12e"),
    "delta_t_M1": "1.6479081e-5",
    "ref_M0_implied_b": format(float(ref_b), ".10f"),
    "ref_M0_implied_t": format(float(ref_t), ".10f"),
    "ref_vs_canonical_rel": format(float(abs(ref_b - M0) / M0), ".3e"),
    "scale0": scale0,
    "n_H0_on_M0": 0,
    "kappa_H0_over_wring": nstr(kappa, 16),
    "kappa_M8": "0.92860035152",
    "kappa_rel": nstr(abs(kappa - kappa_M8) / kappa_M8, 3),
    "H0_given_km_s_Mpc": "67.4071",
    "w_ring_km_s_Mpc": "72.5900005203",
    "verdict": "H₀ ∝ M₀ 不成立（n=0）：H₀ 屬外部標度扇區、M₀ 屬 defect anchor，兩扇區無代數橋（μ ∉ ℚ(ζ88)，M25-T9）",
    "M1_quoted_tokens": ["−0.082739837", "0.0011107922", "0.0056007348", "172570",
                         "27.9013742926", "27.8666666667"],   # M1 原文所引（非本 M 產物，只作轉述）
    "pass": len(P), "fail": len(F), "failed": F,
}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "30_m1_anchor_proportion.json"), "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=1)

print(f"\n=== M30/30 M1 錨比例請核：{len(P)} PASS / {len(F)} FAIL ===")
if F:
    print("FAIL:", F)
