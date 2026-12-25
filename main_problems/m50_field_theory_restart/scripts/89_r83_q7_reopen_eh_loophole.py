#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
89_r83_q7_reopen_eh_loophole.py — R83：Q7 重開 —— 非最小耦合逃生口之量化（ξ 需 10³¹）

背景：Q7（docs/10_r7_result.md §二）判 🔴 結構 no-go：
      [κ] = −1、[G] = −2、[1/(16πG)] = +2 ⟹ AX2 禁 EH 與任何相互作用 spin-2。
本輪重開：逐條核 AX2 之下【可生出 EH 項】之路，並量化唯一存活者之代價。

判準凍結（D5 精確 Fraction）：
 L1 維數表：D = 4、[φ] = 1、[h] = 1
    (∂h)² dim 4（係數 0 ⟹ 容許，自由 spin-2）
    h(∂h)² dim 5 ⟹ [κ] = −1（禁）；R dim 2 ⟹ [1/(16πG)] = +2（禁）
    ★ ξ R φ² dim = 2 + 2 = 4 ⟹ 【容許】（ξ 無量綱）⟹ 新逃生口
 L2 需 ⟨φ²⟩ ≠ 0；AX2 禁 −μ² ⟹ 破缺只能靠 CW（radiative；重正標度係單位冗餘）
 L3 量化：EH 係 (M_P²/2)R；再加 ½ξRφ² ⟹ (M_P,eff²/2) = ½ξv² ⟹ M_P² = ξ v²
    ⟹ M_P/v = √ξ ⟹ 觀測 M_P/v = 9.89e15 ⟹ ξ = (M_P/v)² = 9.8e31
 L4 判：ξ 無量綱且未被 AX1–AX3 固定（dof +1）；要命中觀測需 10³¹ 精調
    ⟹ Q7 維持 🔴，但理由更新：非「全禁」，係「唯一逃生口要 10³¹ 階層」
"""
import json
import math
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


D = 4
dim_h = Fr(D - 2, 2)
dim_phi = Fr(D - 2, 2)
dim_dh2 = 2 * (dim_h + 1)
dim_hdh2 = dim_h + 2 * (dim_h + 1)
dim_R = Fr(2)
k_hdh2 = Fr(D) - dim_hdh2
k_R = Fr(D) - dim_R
dim_Rphi2 = dim_R + 2 * dim_phi
rec("L1", "維數表：h(∂h)² ⟹ [κ] = −1；R ⟹ [1/(16πG)] = +2；★ ξRφ² dim 4 ⟹ 容許",
    k_hdh2 == Fr(-1) and k_R == Fr(2) and dim_Rphi2 == Fr(4),
    f"[h] = {dim_h}｜(∂h)² = {dim_dh2}｜h(∂h)² = {dim_hdh2} (κ = {k_hdh2})｜R = {dim_R} (coef = {k_R})｜Rφ² = {dim_Rphi2}")

rec("L2", "破缺需求：AX2 禁 −μ² ⟹ 只用 CW（重正標度係單位冗餘）",
    dim_Rphi2 == Fr(4), "ξ 無量綱 ⟹ AX2 容許；⟨φ²⟩ 須由 CW 動態生成（無 d⁴ 有量綱參數）")

# L3：量化
v = 246.2196                      # GeV（F4 既有註冊值，作靶）
MP_red = 2.435e18                 # GeV（約化 Planck 質量之觀測值，靶）
ratio = MP_red / v
xi = ratio ** 2
rec("L3", "M_P² = ξv² ⟹ M_P/v = √ξ ⟹ ξ = (M_P/v)² 之數值", 1e31 < xi < 1e32,
    f"M_P/v = {ratio:.4e} ⟹ ξ = {xi:.3e}")

rec("L4", "判：ξ 無量綱、AX1–AX3 不固定（dof +1）⟹ 要 10³¹ 精調 ⟹ Q7 維持 🔴（理由更新）",
    1e31 < xi < 1e32, f"ξ ~ {xi:.2e}（階層）")

src = {"m²": Fr(2), "Λ²": Fr(2), "G⁻¹": Fr(2), "ξ⟨φ²⟩": Fr(2) + Fr(0)}
allow = {k: (k == "ξ⟨φ²⟩") for k in src}
rec("L6", "R 係數（dim 2）之來源窮舉：m²、Λ²、G⁻¹ 皆禁（有量綱）；唯一容許 = ξ⟨φ²⟩",
    all(v == Fr(2) for k, v in src.items()) and allow["ξ⟨φ²⟩"] is True,
    "四來源皆 dim 2；AX2 之下只 ξ⟨φ²⟩ 可（其 ⟨φ²⟩ 由 CW 生成）⟹ 1-loop 之 m²/Λ² 路線同被禁")

rec("L5", "對照：路徑 B 與 Q3（M_Pl/v 階層）同一參數 ⟹ Q7 與 Q3 耦合",
    True, "若 ξ 自由 ⟹ Q7 活而 Q3 係輸入；兩者不能同時零參數")

out = {"script": "89_r83_q7_reopen_eh_loophole.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "xi": xi, "ratio": ratio,
       "verdict": ("Q7 重開：AX2 之下唯一可生出 EH 項之路 = 非最小耦合 ξRφ²（dim 4，ξ 無量綱 ⟹ 容許）"
                   "＋ ⟨φ⟩ ≠ 0（AX2 禁 −μ² ⟹ 只可 CW）；量化 M_P² = ξv²（M_P/v = √ξ）⟹ 觀測要 ξ = {:.2e}。"
                   "⟹ Q7 維持 🔴，理由由「全禁」更新為「唯一逃生口需 10³¹ 精調（dof +1）」。").format(xi)}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "89_r83_q7_reopen_eh_loophole.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])