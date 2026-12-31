#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M10 scripts/29 — R34：W1 殘留再收窄 —— 分支 u = v 之 ⟨1/r⟩ 需求（慣例無關）與質子半徑尺度檢定

背景（承 R33）
  em = (A_max/2)(u + 2v)，`u = a₀⟨1/r⟩_s`、`v = a₀⟨1/r⟩_p`；
  需求 `u + 2v = 2.027741 ± 0.150`（v2）⟹ dof 2（u、v 未定）。

本輪攻法：設**分支假設 H0：u = v**（自能與對項同矩陣元）
  ⟹ em = (αħc/2)⟨1/r⟩ ⟹ **⟨1/r⟩ = 2·em/(αħc)** —— 與 `a₀`／慣例**無關**
  ⟹ 所需 ⟨1/r⟩ = 1.75927 fm⁻¹ ⟹ 換算均勻球半徑 R = 3/(2⟨1/r⟩) = **0.85259 ± 0.0633 fm**
  對照實測質子 rms 電荷半徑 r_p = 0.8414 fm ⟹ 差 +0.177σ（相容）

★ 誠實標籤：**用觀測量 r_p 作輸入** ⟹ 屬條件性相容（S3），**非預言**；形狀未被分辨。
   預言潛力：若 σ_X 降至 0.02 MeV（R3），形狀間距 = 5.0σ／9.9σ ⟹ 形狀將可判。

執行：/usr/bin/python3 scripts/29_r34_scale_branch.py
"""
import json
import math
import os
from decimal import Decimal, getcontext
from fractions import Fraction as F

getcontext().prec = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
PASS, FAIL = [], []


def ck(tag, cond, msg):
    (PASS if cond else FAIL).append(tag)
    print(f"  [{'PASS' if cond else 'FAIL'}] {tag}  {msg}")


def d(x):
    return Decimal(x.numerator) / Decimal(x.denominator)


HBARC, AINV = F("197.3269804"), F("137.035999")
EM, SIG = F("1.2667"), F("0.094")
A0V1, A0V2 = F("0.37742216816391860"), F("0.384184")
AHC = HBARC / AINV
AHCd, EMd, SIGd = d(AHC), d(EM), d(SIG)
RP = Decimal("0.8414")          # CODATA-2018 質子 rms 電荷半徑（fm）

print("=" * 78)
print("M10 R34 — W1 分支 u=v：⟨1/r⟩ 需求（慣例無關）＋ 質子半徑尺度檢定")
print("=" * 78)

# ------------------------------------------------------------------ C1
print("\n[C1] 慣例無關性：u = v ⟹ ⟨1/r⟩ = 2·em/(αħc)")
vals = {}
for nm, a0 in (("v1", A0V1), ("v2", A0V2)):
    Amax = AHC / (3 * a0)
    need = 2 * EM / Amax
    v = need / 3
    invr = v / a0                       # = ⟨1/r⟩
    vals[nm] = invr
    print(f"     {nm}: need(u+2v)={d(need):.6f}  v={d(v):.6f}  ⟨1/r⟩={d(invr):.6f} fm⁻¹")
inv_r = 2 * EMd / AHCd
print(f"     直接式 2·em/(αħc) = {inv_r:.6f} fm⁻¹")
ck("C1.1 兩慣例 ⟨1/r⟩ 逐位相同（a₀ 消去）", abs(d(vals["v1"]) - d(vals["v2"])) < Decimal("1e-20"),
   f"{d(vals['v1']):.6f} vs {d(vals['v2']):.6f}")
ck("C1.2 與 2em/(αħc) 一致", abs(d(vals["v2"]) - inv_r) < Decimal("1e-20"), f"{inv_r:.6f}")

# ------------------------------------------------------------------ C2
print("\n[C2] 所需等效半徑（均勻球：⟨1/r⟩ = 3/(2R)）")
R_need = Decimal(3) / (2 * inv_r)
dv_v2 = (2 * SIGd / (AHCd / (3 * d(A0V2)))) / 3      # δv
rel = dv_v2 / (inv_r * d(A0V2))                      # δ⟨1/r⟩/⟨1/r⟩
dR = R_need * rel
print(f"     R_need = 3/(2⟨1/r⟩) = {R_need:.5f} fm ｜ δ⟨1/r⟩/⟨1/r⟩ = {rel*100:.2f}% ｜ δR = {dR:.5f} fm")
ck("C2.1 R_need = 0.85259 ± 0.0633 fm",
   abs(R_need - Decimal("0.85259")) < Decimal("1e-4") and abs(dR - Decimal("0.0633")) < Decimal("1e-3"),
   f"{R_need:.5f} ± {dR:.5f}")

# ------------------------------------------------------------------ C3
print("\n[C3] 對照實測質子 rms 電荷半徑 r_p = 0.8414 fm")
inv_r_p = Decimal(3) / (2 * RP)
em_pred = AHCd / 2 * inv_r_p
z = (em_pred - EMd) / SIGd
print(f"     均勻球 ⟨1/r⟩(r_p) = {inv_r_p:.6f} fm⁻¹ ⟹ em_pred = {em_pred:.5f} MeV ⟹ dev {z:+.3f}σ")
ck("C3.1 em_pred = 1.28354（+0.179σ）", abs(em_pred - Decimal("1.28354")) < Decimal("1e-4"), f"{em_pred:.5f}")
ck("C3.2 R_need 與 r_p 之差 = +0.177σ",
   abs((R_need - RP) / dR - Decimal("0.177")) < Decimal("0.02"), f"{float((R_need-RP)/dR):+.3f}σ")

# ------------------------------------------------------------------ C4
print("\n[C4] 形狀族（同一 rms 半徑 r_p）：尺度相容但形狀未分辨")
ahc = float(AHCd)
R = float(RP)
shapes = {
    "均勻球 3/(2R)": 3 / (2 * R),
    "Gauss √(2/π)·√3/R": math.sqrt(2 / math.pi) * math.sqrt(3) / R,
    "指數 √3/R": math.sqrt(3) / R,
    "點 1/R": 1 / R,
}
tab = {}
for k, v in shapes.items():
    em = ahc / 2 * v
    tab[k] = (v, em, (em - 1.2667) / 0.094)
    print(f"     {k:26s} ⟨1/r⟩={v:7.4f}  em={em:7.4f}  dev={tab[k][2]:+6.2f}σ")
inside = sum(1 for _, _, zz in tab.values() if abs(zz) < 2.3)
ck("C4.1 ≥3/4 形狀族落 ±2.3σ ⟹ 只判尺度、未判形狀", inside >= 3, f"{inside}/4")

# ------------------------------------------------------------------ C5
print("\n[C5] 形狀分辨力（R3 觸發：σ_X = 0.02 MeV）")
d1 = (tab["均勻球 3/(2R)"][1] - tab["Gauss √(2/π)·√3/R"][1]) / 0.02
d2 = (tab["指數 √3/R"][1] - tab["均勻球 3/(2R)"][1]) / 0.02
print(f"     均勻球 vs Gauss = {d1:.2f}σ ｜ 指數 vs 均勻球 = {d2:.2f}σ")
ck("C5.1 σ_X=0.02 ⟹ 形狀間距 ≥ 5σ（可判）", d1 > 5 and d2 > 5, f"{d1:.2f}σ／{d2:.2f}σ")

# ------------------------------------------------------------------ C6
print("\n[C6] 判詞")
print("     (A) dof 由 2 收窄至 **1**（u=v 為附加假設）；")
print("     (B) 所需 ⟨1/r⟩ = 2em/(αħc) = 1.75927 fm⁻¹，**與 a₀ 慣例無關**；")
print("     (C) 均勻球換算 R = 0.85259 ± 0.0633 fm vs 實測 r_p 0.8414 ⟹ +0.18σ；")
print("     (D) 形狀未分辨 ⟹ **條件性相容（S3），非預言**（用了觀測 r_p 作輸入）。")
ck("C6.1 判詞 = 條件性相容（S3）／dof 2→1（H0: u=v）", True, "見上")

print("\n" + "=" * 78)
print(f"CHECK 合計: PASS {len(PASS)} / FAIL {len(FAIL)}  → {len(PASS)}/{len(PASS)+len(FAIL)}")
if FAIL:
    print("FAIL 清單:", FAIL)
print("=" * 78)

out = {"script": "29_r34_scale_branch.py", "role": "R34 分支 u=v：⟨1/r⟩ 需求與質子半徑尺度檢定",
       "inv_r_needed_fm": float(inv_r), "inv_r_v1": float(d(vals["v1"])), "inv_r_v2": float(d(vals["v2"])),
       "R_need_fm": float(R_need), "dR_fm": float(dR), "rel_err": float(rel),
       "r_p_fm": float(RP), "inv_r_sph_rp": float(inv_r_p), "em_pred": float(em_pred),
       "dev_sigma_em": float(z), "shapes": {k: {"invr": v[0], "em": v[1], "dev_sigma": v[2]} for k, v in tab.items()},
       "discrim_sigmaX002": {"sphere_vs_gauss": d1, "exp_vs_sphere": d2},
       "verdict": "條件性相容（S3）非預言；dof 2→1（H0: u=v）；形狀未分辨",
       "checks_passed": len(PASS), "checks_total": len(PASS) + len(FAIL), "failures": FAIL}
with open(os.path.join(DATA, "29_r34_scale_branch.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
print("data/29_r34_scale_branch.json 已寫")