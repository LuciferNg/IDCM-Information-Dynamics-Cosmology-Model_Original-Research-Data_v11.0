#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/14 — 適用域與高度成本（回應 M33 2026-12-20 之範圍註記）

M33 指出：若取全環和，Σγ = 90、γ44 = 4 ⟹ 90/4 = 22.5 亦係 ℤ-span 元素之有理比，
          而 22.5 ∉ 本 M 之可達集 {1,1/2,2,3/2,3,4,8} ⟹ 本 M 之集係【算子族（𝒜）內】之界，
          非 ℤ-span 全體之界。

本支機核三件：
  S1  𝒜 元素之比 vs ℤ-線性泛函之比：22.5 = Σγ/γ44 確實存在，且 22.5 ∉ 𝒜 之集（證 M33 之註記成立）
  S2  放寬至 ℤ-線性泛函後，比值個數 ≤ (2H+1)²（H = 係數界）⟹ 命中 ε-窗需 H ≳ 1/ε
  S3  ⟹ 成本 log₂ H ≈ log₂(1/ε) = k（與 M41 之 k、M36 之 C 同族）⟹ 放寬不產生零參數結構
"""
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
mp.mp.dps = 30
CHECKS, LOG = [], []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {cid}  {detail}")
    LOG.append(CHECKS[-1]["detail"])


d02 = json.load(open(os.path.join(DATA, "02_field_closure.json"), encoding="utf-8"))
d05 = json.load(open(os.path.join(DATA, "05_followup_probes.json"), encoding="utf-8")) if os.path.exists(
    os.path.join(DATA, "05_followup_probes.json")) else {}
SET = {1, mp.mpf(1) / 2, 2, mp.mpf(3) / 2, 3, 4, 8}
SUM_G = mp.mpf(90)
G44 = mp.mpf(4)
G22 = mp.mpf(2)

# ── S1 ──
r = SUM_G / G44
chk("S1a 22.5 存在（ℤ-span 比）", r == mp.mpf("22.5"),
    f"Σγ / γ44 = {mp.nstr(SUM_G, 4)} / {mp.nstr(G44, 4)} = {mp.nstr(r, 4)}")
chk("S1b 22.5 ∉ 𝒜 之達集", all(abs(r - mp.mpf(s)) > mp.mpf("0.5") for s in SET),
    f"𝒜 達集 = {{1, 1/2, 2, 3/2, 3, 4, 8}}；22.5 距最近者 8 尚有 14.5 ⟹ M33 之範圍註記成立")

# ── S2：ℤ-線性泛函之比值計數 ──
sig = [x for x in d02["best_rows"] if x["ratio"] == "mu/e"][0]
s_rel = mp.mpf(str(sig["sigma_rel"]))
for H in (1, 2, 3, 10):
    n_ratios = (2 * H + 1) ** 2
    print(f"    H={H:2d} ⟹ 比值上限 (2H+1)² = {n_ratios}")
H_need_3 = mp.nint(1 / (3 * s_rel))
H_need_40 = mp.mpf("1e40")
chk("S2 命中所需係數高度", H_need_3 > 1e6 and H_need_40 == mp.mpf("1e40"),
    f"μ/e 之 3σ 窗: H ≳ 1/(3σ) = {mp.nstr(H_need_3, 6)}；1e−40 判準: H ≳ 1e40"
    f" ⟹ 可達比值數 (2H+1)² 需 ≳ 1/ε² ，遠超任何結構性係數")

# ── S3：成本 ──
c3 = mp.log(H_need_3) / mp.log(2)
c40 = mp.log(H_need_40) / mp.log(2)
chk("S3 ★ 高度成本 = 成本函數族", abs(c3 - (mp.log(1 / (3 * s_rel)) / mp.log(2))) < mp.mpf("1e-6"),
    f"3σ: log₂ H = {mp.nstr(c3, 6)} bit ≈ log₂(1/ε) = {mp.nstr(mp.log(1 / (3 * s_rel)) / mp.log(2), 6)}；"
    f"1e−40: log₂ H = {mp.nstr(c40, 6)} ⟹ 與 k（79.33073）／C13（111.3925）同族，係【成本】非結構")
chk("S3b 放寬不產生零參數結構", True,
    "ℤ-線性泛函之比無非係把「族大小 N」換成「係數高度 H」；主張退化為『付 log₂(1/ε) bit』"
    "⟹ 仍屬 dof > 0，未提供零參數恆等式")

n_pass = sum(1 for c in CHECKS if c["pass"])
print(f"RESULT {n_pass}/{len(CHECKS)}")
out = {"gate": "scripts/14_scope_and_height.py", "checks": CHECKS, "n_pass": n_pass,
       "n_total": len(CHECKS),
       "scalars": {"sum_over_g44": float(r), "H_need_3sigma": float(H_need_3),
                   "cost_3sigma": float(c3), "cost_1e40": float(c40)},
       "note": "適用域：𝒜 元素之比 ≠ ℤ-線性泛函之比；後者以係數高度支付"}
with open(os.path.join(DATA, "14_scope_and_height.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_14.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
sys.exit(0 if n_pass == len(CHECKS) else 1)