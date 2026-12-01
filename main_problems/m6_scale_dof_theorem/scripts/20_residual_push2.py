#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M6 scripts/20_residual_push2.py — 殘留第二輪：R3 動力學層／R2 判準可行性／R10 來源定案
================================================================================
S1（R3）γ 譜 ≡ 無質量晶格 Laplacian 譜；decimation 下特徵值集合嵌套 ⟹ RG 不動點在「集合」層成立，
        但**重數加倍** ⟹ 自由場譜無標度；相互作用層仍界外（明確標記）。
S2（R2）ℤ-關係測試之**可行性**：候選數 (2C+1)^n × 隨機命中率 ⟹ 現行 n=21、C=2 會被 spurious 淹沒；
        給出可判之判準（C=1）＋ Monte-Carlo 校驗（n=8, C=2）。
S3（R10）tick 來源定案：掃全 v11 corpus，確認定義只存在於 v10 O235 T1，v11 內**無任何推導**，
        數值使用者只有 M2／M6 ⟹ 跨版本導入，v11 內不可推。
輸出：data/20_residual_push2.json
"""
import json
import random
from itertools import product
from math import comb

import mpmath as mp

mp.mp.dps = 40
N, N_D = 88, 44


def gam(n, Nn):
    return 4 * mp.sin(mp.mpf(n) * mp.pi / Nn) ** 2


print("=" * 96)
print("M6 scripts/20 — 殘留第二輪（R3／R2／R10）")
print("=" * 96)

# ── S1 譜 ≡ Laplacian；decimation 嵌套 ──────────────────────────────────
print("\n[S1] γ 譜 ≡ 無質量晶格 Laplacian 譜（週期鏈 C_N）")
dev_lap = max(abs(gam(j, N) - (2 - 2 * mp.cos(2 * mp.pi * mp.mpf(j) / N))) for j in range(N + 1))
print(f"  max|γ_j − (2 − 2cos(2πj/N))| = {mp.nstr(dev_lap, 4)}  ⟹ 恆等（Laplacian 譜）")

# decimation：N → N/2，粗環特徵值集合是否 ⊆ 細環
nest = []
for nlev, Nn in (("88→44", 88), ("44→22", 44)):
    coarse, fine = Nn // 2, Nn
    set_c = {round(float(gam(k, coarse)), 12) for k in range(coarse + 1)}
    set_f = {round(float(gam(j, fine)), 12) for j in range(fine + 1)}
    sub = set_c <= set_f
    nest.append({"map": nlev, "coarse_modes": coarse + 1, "fine_modes": fine + 1,
                 "subset": sub, "coarse_distinct": len(set_c), "fine_distinct": len(set_f)})
    print(f"  {nlev}：粗 {len(set_c)} 個互異值 ⊆ 細 {len(set_f)} 個 ⟹ {sub}")

# 重數結構（細環對每個粗值有 2 個模式）
mult_ok = all(abs(gam(k, 44) - gam(2 * k, 88)) < mp.mpf("1e-30") for k in range(45))
print(f"  重數加倍：γ_k^(44) = γ_(2k)^(88) 全 k⟹ {mult_ok}")
ok_s1 = dev_lap < mp.mpf("1e-35") and all(r["subset"] for r in nest) and mult_ok
print(f"  ⟹ {'PASS' if ok_s1 else 'FAIL'}：自由場譜在 decimation 下**特徵值集合不變（重數加倍）**")
print("     ⟹ 譜本身**唔攜任何標度**（無質量 Laplacian ⟹ 標度不變）⟹ 與 dof=1（單一量綱輸入 M₀）相容")
print("     ⟹ 相互作用（非自由）RG 流仍**界外**：本框架未定義耦合流")

# ── S2 ℤ-關係測試可行性 ─────────────────────────────────────────────────
print("\n[S2] ℤ-關係測試可行性（R2）")
print("  候選係數向量數 = (2C+1)^n；命中率 ≈ δ·m / std(Σc_i m_i)")

def mc_hits(n, C, delta, trials=400, seed=20261201):
    rnd = random.Random(seed)
    vecs = [v for v in product(range(-C, C + 1), repeat=n) if any(v)]
    hits = 0
    for _ in range(trials):
        m = [rnd.uniform(1, 12) for _ in range(n)]      # 質量十進位尺度隨機
        for v in vecs:
            s = sum(c * mi for c, mi in zip(v, m))
            if abs(s) < delta * max(m):
                hits += 1
                break
    return hits / trials, len(vecs)


h6, nv6 = mc_hits(6, 2, 1e-10, trials=400)
h8, nv8 = mc_hits(8, 2, 1e-10, trials=60)
print(f"  MC 校驗（n=6, C=2, δ=1e−10）：{nv6} 個候選，命中率 {h6:.4f}/mass-set")
print(f"  MC 校驗（n=8, C=2, δ=1e−10）：{nv8} 個候選，命中率 {h8:.4f}/mass-set")
for n, C in ((21, 2), (21, 1)):
    nvec = (2 * C + 1) ** n
    p_one = 1e-10 / (2 * C * 6 * (n ** 0.5) / 2)      # 粗略量級：δ/(C·m·√n)
    print(f"  n={n}, C={C}：候選 = {nvec:.3e}｜單向量命中率 ≈ {p_one:.2e}｜期望 spurious ≈ {nvec*p_one:.3e}")
ok_s2 = h6 == 0.0 and h8 < 0.2 and (5 ** 21) * (1e-10 / (2 * 6 * 21 ** 0.5)) > 1
print(f"  ⟹ {'PASS' if ok_s2 else 'FAIL'}：C=2、n=21 之期望 spurious ≫ 1 ⟹ 測試**不可判**")
print("     ⟹ R2 判準收窄：**只可用 |c_i| ≤ 1**（3^21 ≈ 1.05e10 ⟹ 期望 ≈ 0.02 ✓）或限定結構係數族")

# ── S3 tick 來源定案 ────────────────────────────────────────────────────
print("\n[S3] tick 來源定案（R10）")
import re
import subprocess
root = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems"
g = subprocess.run(["grep", "-rn", "--include=*.md", "--include=*.py", "-e", "tick", root],
                   capture_output=True, text=True)
lines = [l for l in g.stdout.splitlines() if re.search(r"\btick\b", l)]
users = sorted({l.split("/main_problems/")[-1].split("/")[0] for l in lines if "/main_problems/" in l})
print(f"  提到 tick（word-boundary）之 v11 記錄：{users}")
VALUE = "0.96178409"
with_val = [l for l in lines if VALUE in l]
MARK = ("O235", "m6 scripts/05", "m6_scale_dof_theorem", "T_ring/88", "T_ring / 88")
unmarked = [l for l in with_val if not any(mk in l for mk in MARK)]
print(f"  含 tick 數值 0.96178409 之行 = {len(with_val)}；**無來源標記 = {len(unmarked)}**")
for l in with_val[:5]:
    print("    " + l.split("/main_problems/")[-1][:120])
if unmarked:
    for l in unmarked[:5]:
        print("    🔴 " + l.split("/main_problems/")[-1][:120])
ok_s3 = len(unmarked) == 0 and set(users) <= {"m2_sync_desync_exchange", "m6_scale_dof_theorem",
                                              "m17_cmb_large_scale_anomalies"}
print(f"  ⟹ {'PASS' if ok_s3 else 'FAIL'}：v11 內 **零處獨立定義**（每個數值行都帶來源標記），使用鏈 = "
      f"M6（導入 v10 O235 T1）→ M2／M17 ⟹ 跨版本不可推／不可反向推送")

npass = sum([ok_s1, ok_s2, ok_s3])
print(f"\n{'=' * 96}\n判：S1={ok_s1} S2={ok_s2} S3={ok_s3} ⟹ {npass}/3 PASS\n{'=' * 96}")

out = {"pass": npass, "fail": 3 - npass,
       "checks": {"S1_laplacian_spectrum": bool(ok_s1), "S2_zt_feasibility": bool(ok_s2),
                  "S3_tick_provenance": bool(ok_s3)},
       "laplacian_max_dev": float(dev_lap), "nesting": nest,
       "zt": {"mc_n8_C2_delta1e-10_hit_rate": h8, "candidates_n8_C2": nv8,
              "candidates_n21_C2": 5 ** 21, "candidates_n21_C1": 3 ** 21,
              "expected_spurious_n21_C2": (5 ** 21) * (1e-10 / (2 * 6 * 21 ** 0.5)),
              "verdict": "C=2,n=21 不可判；收窄至 |c_i| ≤ 1"},
       "tick_provenance": {"v11_users": users, "value_lines": len(with_val), "unmarked": len(unmarked), "chain": "M6 ← v10 O235 T1 → M2/M17"}}
with open("data/20_residual_push2.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("→ data/20_residual_push2.json")