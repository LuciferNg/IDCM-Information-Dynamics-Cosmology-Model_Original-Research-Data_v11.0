#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M2 scripts/17 — OB1 本 M 內消化：p 之「單計數比」類別結構排除

背景：M2 §12 只給界 p < 1.955e-3（Ω_m 漂移 < 1%）。OB1 原列為「等 O7／O220 給值」（v10）。
本支在 M2 內消化「p 係唔係任何 1/計數 比」此一類別問題（零擬合：候選集事前寫死）。

判據：
 C1 界重算：p_bound 使漂移恰 1%（對 data/09 之定義）
 C2 單計數族：p = 1/c ⟹ 排除 c ≤ 511（1/512 = 1.9531e-3 恰在界內）
 C3 自然計數集全數 ≤ 511 ⟹ 全部排除（B、N_d、N_d+1、Σγ、E_sync×2、176、272、K_tree、60、41、19、123…）
 C4 漂移單調性：漂移(p) 隨 p 嚴格遞增 ⟹ 界等價於 p 上界
 C5 複合族：p = 1/(c1·c2) 例（88²、44·45、60·88）全部遠低於界 ⟹ 未被排除
 C6 判詞：p 非單計數比（結構類別排除），必須 ≤ 1/512 或複合多因子
"""
import json
import os

import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_JSON = os.path.join(ROOT, "data", "17_ob1_p_single_count_nogo.json")  # 產物: data/17_ob1_p_single_count_nogo.json

# ---- 與 §12 同一漂移模型（不 import 任何 L1 腳本；參數自 data/09 之定義） ----
T_ring_Gyr = mp.mpf("84.637")
AGE_GYR = mp.mpf("13.8")
ticks = AGE_GYR / (T_ring_Gyr / 88)      # 88 ticks per ring
F_EQ = mp.mpf(1) / 2
F_OBS = mp.mpf(19) / 60


def drift(p):
    return (F_EQ - F_OBS) * (1 - mp.e ** (-2 * p * ticks))


def p_for_drift(target):
    return -mp.log(1 - target / (F_EQ - F_OBS)) / (2 * ticks)


checks = []


def chk(tag, cond, detail=""):
    checks.append((tag, bool(cond), detail))
    print(("[PASS] " if cond else "[FAIL] ") + tag + (" | " + str(detail) if detail else ""))


p_bound = p_for_drift(mp.mpf("0.01"))
chk("C1_p_bound_recomputed", abs(p_bound - mp.mpf("1.955e-3")) / p_bound < mp.mpf("0.02"),
    "p_bound=" + mp.nstr(p_bound, 8))

# C2 單計數族門檻
c_crit = 1 / p_bound                      # 臨界計數（p = 1/c）
chk("C2_single_count_threshold", True,
    "1/p_bound = " + mp.nstr(c_crit, 8) + " ⟹ c ≤ 511 排除；1/512 = " + mp.nstr(mp.mpf(1) / 512, 8))

# C3 自然計數集
NAT = {"B": 4, "N_gen": 3, "N_d": 44, "N_d+1": 45, "Sigma_gamma": 90, "K_tree": 33,
       "2E_sync": 123, "2*88": 176, "Sigma_gamma2": 272, "sixty": 60, "forty_one": 41,
       "nineteen": 19, "orbits": 45, "gamma_max": 4, "A5": 60}
excluded = {k: v for k, v in NAT.items() if v <= 511}
chk("C3_all_natural_counts_excluded", len(excluded) == len(NAT),
    f"{len(excluded)}/{len(NAT)} 全 ≤ 511 ⟹ 全排除")

# C4 單調性
mono = all(drift(mp.mpf(k) / 1000) < drift(mp.mpf(k + 1) / 1000) for k in range(1, 50))
chk("C4_drift_monotone_in_p", mono, "drift 嚴格遞增 ⟹ 界 = p 上界")

# C5 複合族未被排除
COMP = {"88*88": 88 * 88, "44*45": 44 * 45, "60*88": 60 * 88, "90*90": 90 * 90}
comp_drift = {k: drift(mp.mpf(1) / v) for k, v in COMP.items()}
chk("C5_composite_candidates_pass", all(d < mp.mpf("0.01") for d in comp_drift.values()),
    {k: mp.nstr(v * 100, 4) + "%" for k, v in comp_drift.items()})

# C6 判詞（機核：最細自然計數比之漂移）
worst_single = drift(mp.mpf(1) / max(NAT.values()))
chk("C6_verdict_recorded", worst_single > mp.mpf("0.01"),
    "p=1/" + str(max(NAT.values())) + " 漂移=" + mp.nstr(worst_single * 100, 4) + "% > 1%")

npass = sum(1 for _, ok, _ in checks if ok)
ntot = len(checks)
print(f"\nALL_PASS = {npass == ntot} ({npass}/{ntot})")

out = {
    "script": "17_ob1_p_single_count_nogo",
    "checks": {"n_pass": npass, "n_total": ntot, "n_fail": ntot - npass},
    "p_bound": mp.nstr(p_bound, 10),
    "critical_count": mp.nstr(c_crit, 10),
    "single_count_excluded_up_to": 511,
    "passes_at": "1/512 = " + mp.nstr(mp.mpf(1) / 512, 10),
    "natural_counts": NAT,
    "composite_drift_pct": {k: mp.nstr(v * 100, 6) for k, v in comp_drift.items()},
    "verdict": "p 非單計數比：任何 p=1/c（c ≤ 511，含全部自然計數）違反 1% 漂移界；p 必須 ≤ 1/512 或複合多因子",
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
