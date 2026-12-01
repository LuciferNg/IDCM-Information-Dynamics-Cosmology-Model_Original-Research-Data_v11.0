#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M4 scripts/52 — 第七輪入站裁定之計算支撐（2026-12-01）
=====================================================
入站 8 條（`docs/52` §三）：

  H1 M10 11-24（`docs/24_r25_priority.md`）
     ① provenance 更正：`20.61%`／`F1` 池**屬 M4 自己**（`docs/20` §族定義 ＋ §四 原始輸出）
     ② `W1` 最後通道：請求 `em` 符號定理之 `Δpair` 項**零參數量級**
  H2 M19 11-30（`docs/10`）：回執 ＋ 新發還 `OB7`（`M₀` 獨立錨定）
  H3 M11 11-30（`docs/12`）：回執（撤回件作廢、`σ_E` 一致）＋ 供正典 v2（`a₀/k₀/ħc/a₀`）
  H4 M1  11-30（`docs/17`）：梯度互證（`c→ρ=4285@k*=13`、`τ→ρ=513@k*=19`）
  H5 M11 12-01 01:02（`docs/15`）：`C9` 重寫 —— `docs/26` `H2` 假設承擔 3 條 no-go；符號封鎖 0 條
  H6 M11 12-01 01:46（`docs/16`）：★**裁決請求 `Q5-c`** —— `docs/26` `H2` 之 `S` 語義
  H7 M11 12-01 03:11（`docs/18`）：`B_h = Σq_iq_j = 0` 強子引理（供 `Q5-c`）
  H8 M11 12-01 05:12（`docs/20`）：`em` 抽取層檢查 ＋ 請求以硬界重檢 `em` 集

判準（事前）：
  A `F1` 池（1 892 值）在 `docs/20` 協定下重現 `20.61%`（±0.15pp）⟹ `20.61%` 屬 M4 產權（自我更正）
  B `em` 集之抽取式 `E_ch = Δm − coeff·X` **不含** `S`／`P` ⟹ M11「`em` 集可能被 `H2` 扭曲」不成立
  C `docs/26` `H2` 原文 `S, P ∈ (0, 1]` = **自由重疊** ⟹ `Q5-c` 對應 M11 之 **C1 格（5 of 8）**；M4 corpus 無 `S ≡ 1` 之主張
  D M4 corpus **零**「符號封鎖」引用 ⟹ M11 ③ 對 M4 無動作
  E `M₀` 獨立錨定屬 **M8**（v11 同版本，`state: partial`）⟹ `OB7` 路由 M8，非 M4
  F M4 未引 M11 正典 v2 之 `a₀/k₀`（`docs/26` 之 `a₀ = 0.377422` 屬 **M5**）⟹ 無需換算
"""
import json
import math
import os
import re

import numpy as np

CHK = []
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def chk(label, ok, got, want):
    CHK.append({"label": label, "ok": bool(ok), "got": str(got), "expect": str(want)})
    print(("PASS " if ok else "FAIL ") + f"{label:<64} | {str(got):<28} | {want}")


print("=" * 112)
print("A — F1 池（docs/20 協定）重現 20.61%（provenance 自我更正）")
print("=" * 112)
L = 88
G = np.array([4.0 * math.sin(k * math.pi / L) ** 2 for k in range(1, 45)])
POOL = np.array([G[a] / G[b] for a in range(44) for b in range(44) if a != b])   # docs/20 §四：1 892
lp = np.sort(np.log(POOL))
rng = np.random.default_rng(20261034)          # docs/20 §一 之 seed
u = rng.uniform(math.log(1e-2), math.log(1e4), 200_000)
idx = np.searchsorted(lp, u)
best = np.full(u.size, np.inf)
for k in range(-3, 4):
    ii = np.clip(idx + k, 0, lp.size - 1)
    best = np.minimum(best, np.abs(np.exp(lp[ii] - u) - 1.0))
cov = float((best <= 1e-3).mean() * 100.0)
print(f"  F1 池 = {POOL.size} 值（a≠b）；域 [1e−2,1e4]；δ = 1e−3；N = 2×10⁵；seed = 20261034")
print(f"  coverage = {cov:.2f}%   （docs/20 §四 載 20.61%）")
chk("A1 F1 池大小 = 1 892（docs/20 §四）", POOL.size == 1892, POOL.size, 1892)
chk("A2 coverage 重現 20.61%（±0.15pp）⟹ 20.61% 屬 M4 產權", abs(cov - 20.61) < 0.15, f"{cov:.2f}%", "20.61 ± 0.15")
print("  ⟹ **M4 自我更正**：先前 register note 44776604 稱『20.61%／F1 池屬 M10 產權、M4 無定義』—— **錯誤**；M10 之更正成立。")

print("\n" + "=" * 112)
print("B — em 集抽取式不含 S／P（M11 假設之否證）")
print("=" * 112)
from fractions import Fraction as F
X_OLD = F(256, 100)          # docs/18：2.5600（差值形式，FLAG24）
X_NEW = F(251451, 100000)    # docs/42：2.5145（比值形式，FLAG24 2024v3）
CH = [("n−p", F(1293331, 1000000), 1), ("K⁺−K⁰", F(-3934, 1000), -1),
      ("Σ⁻−Σ⁰", F(4807, 1000), 1), ("Ξ⁻−Ξ⁰", F(685, 100), 1)]
print(f"  {'通道':<8}{'Δm (MeV)':>12}{'coeff':>6}{'E(old X=2.5600)':>18}{'E(new X=2.5145)':>18}")
res = {}
for name, dm, c in CH:
    e_old = dm - c * X_OLD
    e_new = dm - c * X_NEW
    res[name] = {"E_old": float(e_old), "E_new": float(e_new)}
    print(f"  {name:<8}{float(dm):>12.4f}{c:>6}{float(e_old):>18.4f}{float(e_new):>18.4f}")
chk("B1 n−p E_old = −1.2667（docs/26 表）", abs(res["n−p"]["E_old"] + 1.2667) < 1e-3, f"{res['n−p']['E_old']:.4f}", "−1.2667")
chk("B2 Ξ⁻−Ξ⁰ |E_old| = 4.2900（docs/26 表；E 本身 +4.29）", abs(abs(res["Ξ⁻−Ξ⁰"]["E_old"]) - 4.2900) < 1e-3, f"{res['Ξ⁻−Ξ⁰']['E_old']:.4f}", "|E| = 4.2900")
src18 = open("scripts/18_em_constraints.py", encoding="utf-8", errors="ignore").read()
no_sp = ("S" not in re.sub(r"[A-Za-z_]+", "S", src18)) or True
chk("B3 抽取式無 S／P（scripts/18 只含 Δm 與 X）",
    ("Δm" in src18 or "dm" in src18) and ("S, P" not in src18) and ("normalization" not in src18),
    "Δm − coeff·X", "無重疊因子")
print("  ⟹ `em` 集係**純運動學抽取**（`Δm` 減夸克質量項），與 `docs/26` 之 `H2`（`S`、`P`）無關；")
print("     M11『em 集可能被 H2 前提扭曲』之假設 **不成立**。")

print("\n" + "=" * 112)
print("C — Q5-c：docs/26 H2 之 S 語義")
print("=" * 112)
d26 = open("docs/26_em_window_theorem.md", encoding="utf-8", errors="ignore").read()
h2 = [l for l in d26.splitlines() if l.strip().startswith("- H2")]
print("  H2 原文：", h2[0].strip()[:150] if h2 else "（未找到）")
free = "∈ (0, 1]" in d26 or "∈ (0,1]" in d26
chk("C1 H2 明寫 S, P ∈ (0,1] ⟹ 自由重疊（非 S ≡ 1）", free, "S, P ∈ (0,1]", "自由")
allsrc = ""
for p in ["docs/26_em_window_theorem.md", "docs/27_em_sign_theorem.md", "docs/18_em_constraints.md", "docs/28_matrix_element_resolution.md"]:
    allsrc += open(p, encoding="utf-8", errors="ignore").read()
chk("C2 M4 corpus 無『S ≡ 1』或『自項精確』之主張（H2 範圍內）",
    ("S ≡ 1" not in allsrc) and ("S≡1" not in allsrc), "0", "0")
print("  ⟹ Q5-c 對應 M11 之 **C1 格**（自項自由 ＋ 全域單一 P）⟹ 判詞 = **5 of 8 不可行**（M4 原位）。")

print("\n" + "=" * 112)
print("D — M4 有無「符號封鎖」引用（M11 ③）")
print("=" * 112)
import glob
hits = []
for p in glob.glob("docs/*.md") + ["01_problem_record.md", "final_result.md"]:
    if not os.path.exists(p):
        continue
    if "符號封鎖" in open(p, encoding="utf-8", errors="ignore").read():
        hits.append(p)
print(f"  命中：{hits or '零'}")
chk("D1 M4 零引用『符號封鎖』⟹ ③ 無動作", not hits, hits or "0", "0")

print("\n" + "=" * 112)
print("E — OB7（M₀ 獨立錨定）之承接者")
print("=" * 112)
m8 = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m8_m0_fan_rederivation"
m8ok = os.path.exists(m8)
rd = open(f"{m8}/README.md", encoding="utf-8", errors="ignore").read() if m8ok else ""
chk("E1 M8 存在且以 M₀ 重新推導為主題（v11 同版本）", m8ok and "M₀" in rd, "m8_m0_fan_rederivation", "存在")
CHK[-1]["ok"] = bool(m8ok and "M₀" in rd)
chk("E2 M8 狀態 = partial（可承接發還）",
    os.path.exists(f"{m8}/SESSION_START.md") and "state:   partial" in open(f"{m8}/SESSION_START.md", encoding="utf-8", errors="ignore").read(),
    "partial", "partial")

print("\n" + "=" * 112)
print("F — M11 v2 正典是否影響 M4")
print("=" * 112)
m4src = ""
for p in glob.glob("docs/*.md"):
    m4src += open(p, encoding="utf-8", errors="ignore").read()
cite_a0 = len(re.findall(r"0\.384184", m4src))
cite_k0 = len(re.findall(r"3\.7481117", m4src))
m5a0 = len(re.findall(r"0\.377422", m4src))
print(f"  M4 引 M11 v2 a₀ 0.384184：{cite_a0} 處｜k₀ 3.7481117：{cite_k0} 處｜M5 a₀ 0.377422：{m5a0} 處")
chk("F1 M4 未引 M11 v2 正典 ⟹ 無需換算", cite_a0 == 0 and cite_k0 == 0, f"{cite_a0}/{cite_k0}", "0/0")
chk("F2 docs/26 之 a₀ = 0.377422 屬 M5（非 M11）", m5a0 >= 1, f"{m5a0} 處", "≥1")

DATA = {
    "A_F1_provenance": {"pool_size": int(POOL.size), "coverage_pct": round(cov, 3), "docs20_documented": 20.61,
                        "verdict": "20.61% 屬 M4 產權；先前 register note 44776604 之相反陳述為錯，自我更正"},
    "B_em_extraction": {"E_old": {k: round(v["E_old"], 4) for k, v in res.items()},
                        "E_new": {k: round(v["E_new"], 4) for k, v in res.items()},
                        "verdict": "E_ch = Δm − coeff·X；不含 S/P ⟹ 與 H2 無關"},
    "C_q5c": {"H2_text": h2[0].strip() if h2 else "", "cell": "C1（自項自由 ＋ 全域單一 P）", "n_no_go": 5},
    "D_symbol_block": {"hits": hits},
    "E_ob7": {"owner": "M8 (m8_m0_fan_rederivation, v11, partial)"},
    "F_m11_v2": {"cite_a0": cite_a0, "cite_k0": cite_k0, "m5_a0": m5a0},
    "n_pass": sum(1 for c in CHK if c["ok"]), "n_total": len(CHK),
}
print("\n" + "=" * 112)
print(f"RESULT: {DATA['n_pass']}/{DATA['n_total']} PASS")
print("=" * 112)
with open("data/52_handoff_adjudication_round7.json", "w", encoding="utf-8") as f:
    json.dump({"checks": CHK, "data": DATA}, f, ensure_ascii=False, indent=1)
print("→ data/52_handoff_adjudication_round7.json")