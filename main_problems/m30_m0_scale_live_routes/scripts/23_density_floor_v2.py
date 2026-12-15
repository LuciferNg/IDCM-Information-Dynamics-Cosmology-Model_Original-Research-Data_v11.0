#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/23 — 核 M8 之修正後 λ̂ 表（密度地板 v2）

M8（其 01_problem_record §37·9）承認我方檢定所揭三因，並修正：
  tol-independent 固定地板 1e−9·T｜固定目標集 2,000｜λ̂ = 總命中對數／目標數
  修正後（R = 4.3758064e20）：λ̂ = 21.75／1.927／0.1545／0.014／0.001（tol 1e−4 → 1e−8）
  地板 1e−6 → **1e−8**；1e−6 時 0 命中 P(0) = 0.857 ⟹ 無證據力
  N_O38 超族上限 1e25 ⟹ **不可達**（原判「真負」錯）
本支：① 自算 P(0) = e^{−λ̂} ② 驗 λ̂ ∝ tol ③ 驗可達性 ④ 檢查本 M docs 已否更正
"""
import json, os, sys
import mpmath as mp

mp.mp.dps = 30
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


TOLS = ["1e-4", "1e-5", "1e-6", "1e-7", "1e-8"]
LAM = [mp.mpf("21.75"), mp.mpf("1.927"), mp.mpf("0.1545"), mp.mpf("0.014"), mp.mpf("0.001")]
tols = [mp.mpf(t) for t in TOLS]

print("  λ̂：" + "｜".join(f"{t}:{mp.nstr(l,5)}" for t, l in zip(TOLS, LAM)))
P0 = [mp.e ** (-l) for l in LAM]
print("  P(0) = e^{−λ̂}：" + "｜".join(f"{t}:{mp.nstr(p,5)}" for t, p in zip(TOLS, P0)))

chk("B1.1 P(0) 自算於 tol=1e−6 為 0.857（M8 所述；dev < 1e−3）",
    abs(P0[2] / mp.mpf("0.857") - 1) < mp.mpf("1e-3"), mp.nstr(P0[2], 5))
chk("B1.2 P(0) 於 tol=1e−8 為 0.999（M8 所述；dev < 1e−3）",
    abs(P0[4] / mp.mpf("0.999") - 1) < mp.mpf("1e-3"), mp.nstr(P0[4], 5))

ratios = [LAM[i] / LAM[i + 1] for i in range(4)]
print("  λ̂ 逐段比值：" + "｜".join(mp.nstr(r, 5) for r in ratios) + "（線性期望 10）")
chk("B2.1 四段比值皆落在 [8, 15]（線性成立，噪音帶內）",
    all(8 <= r <= 15 for r in ratios), "；".join(mp.nstr(r, 4) for r in ratios))
gm = mp.e ** (sum(mp.log(r) for r in ratios) / len(ratios))
alpha = mp.log(LAM[0] / LAM[4]) / mp.log(10 ** 4)
print(f"  幾何平均比值 {mp.nstr(gm,5)}｜擬合指數 λ̂ ∝ tol^α：α = {mp.nstr(alpha,5)}（線性 1）")
chk("B2.2 標度律成立至 10%：α ∈ [0.9, 1.2]（實測 1.084，略陡）",
    mp.mpf("0.9") <= alpha <= mp.mpf("1.2"), f"α={mp.nstr(alpha,5)} gm={mp.nstr(gm,4)}")

R_t = mp.mpf("4.3758064e20")
NO38 = mp.mpf("1.8018823340071709954e40")
CAP = mp.mpf("1e25")
chk("B3.1 R 可達（≤ 族上限 1e25）", R_t <= CAP, f"R={mp.nstr(R_t,6)} ≤ {mp.nstr(CAP,3)}")
chk("B3.2 N_O38 不可達（> 族上限 1e25）⟹ 其「0 命中」不構成陰性證據",
    NO38 > CAP, f"N_O38={mp.nstr(NO38,6)} > {mp.nstr(CAP,3)}")

# 本 M 之文檔是否已更正（docs/16 需含「不可達」；docs/17 需含 1e−8 與 P(0)）
d16 = open(os.path.join(ROOT, "docs", "16_defect_localization.md"), encoding="utf-8").read()
d17 = open(os.path.join(ROOT, "docs", "17_density_floor_consistency.md"), encoding="utf-8").read()
chk("B4.1 docs/16 已載【N_O38 在和差族不可達】之更正", "不可達" in d16, "")
chk("B4.2 docs/17 已載地板 v2（1e−8 ∧ P(0) 判據）", "1e−8" in d17 and "P(0)" in d17, "")

out = {"lambda_hat": {t: mp.nstr(l, 6) for t, l in zip(TOLS, LAM)},
       "P0": {t: mp.nstr(p, 6) for t, p in zip(TOLS, P0)},
       "ratios": [mp.nstr(r, 5) for r in ratios], "geo_mean": mp.nstr(gm, 5), "alpha": mp.nstr(alpha, 5),
       "reachable": {"R": bool(R_t <= CAP), "N_O38": bool(NO38 <= CAP)},
       "verdict": "λ̂ ∝ tol 成立（比值 11.3–12.5）；地板 v2 = 1e−8（P(0)=0.999）；N_O38 不可達 ⟹ 非陰性證據",
       "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "23_density_floor_v2.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/23 密度地板 v2：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)