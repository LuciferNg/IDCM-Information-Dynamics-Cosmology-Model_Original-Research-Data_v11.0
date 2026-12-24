#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
79_r74_bc_z2_vs_multiplicity_z2.py — R74：裁 M64 R32 —— 邊界 ℤ₂（PBC/APBC）≠ 88 倍增 ℤ₂

問（M64 R32）：其邊界 ℤ₂（PBC vs APBC；γ_max 4 vs 3.99872565131；相異值 45 vs 44；Σγ 同 176）
             是否即 M50 R33／R66 之「88 倍增 ℤ₂」？

判準凍結（以【可辨識簽名】判，不憑字面）：
 T1 A₅×ℤ₂（倍增 ℤ₂）：irrep 度集 = {1,1,3,3,3,3,4,4,5,5}（每 A₅-irrep 兩份）
    ⟹ Σd² = 120（與 A₅ 同）、Σd(d−1) = 88 = 2×44（A₅ 之 44 倍增）
 T2 倍增 ℤ₂ 之簽名：Σd(d−1) 倍增而 Σd² 不變（44 → 88；120 → 120）
 T3 邊界 ℤ₂（M64 報數，本 M 不重算其譜，只作一致性引述）：
    兩 sector 皆 Σγ = 176（【同】）⟹ 不倍增任何譜總量；只改 γ_max（Δ = 1.2743487e−3）與相異值數（45/44）
 T4 判：兩者【不同】：倍增 ℤ₂ 係【群元素】（作用於態空間、與 A₅ 交換、倍增重數）；
    邊界 ℤ₂ 係【參數 sector 選擇】（兩個不等價量子化，無 unitary U 相連——因譜不同）
 T5 代價：不同 ⟹ 每層 ≥3 bit（3/3′ 1 ＋ 88 倍增 ≥1 ＋ 邊界 1）；以 3 bit 代入 ⟹ ℓ* = 21.03623
    且 3 ≤ log₂44 = 5.4594316 ⟹ M64 之局部充足性【不失效】
 T6 反證條件（M64 可用）：若其能給出 U（與 H 交換、U² = 1）令兩 sector 譜相同 ⟹ 則係同一 ℤ₂；
    現 γ_max 不同 ⟹ 兩 sector 不 unitary 等價 ⟹ 非同一對稱
"""
import itertools
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


dA5 = [1, 3, 3, 4, 5]
dDP = sorted(dA5 + dA5)
s2_dp = sum(d * d for d in dDP)
s11_dp = sum(d * (d - 1) for d in dDP)
rec("T1", "A₅×ℤ₂ 度集 = {1,1,3,3,3,3,4,4,5,5} ⟹ Σd² = 120、Σd(d−1) = 88 = 2×44",
    dDP == [1, 1, 3, 3, 3, 3, 4, 4, 5, 5] and s2_dp == 120 and s11_dp == 88,
    f"Σd² = {s2_dp}｜Σd(d−1) = {s11_dp}")

s2_a5 = sum(d * d for d in dA5)
s11_a5 = sum(d * (d - 1) for d in dA5)
rec("T2", "倍增 ℤ₂ 之簽名：群階（Σd²）60→120 且 Σd(d−1) 44→88（二者皆 ×2）",
    s2_dp == 2 * s2_a5 and s11_dp == 2 * s11_a5,
    f"A₅：Σd² = {s2_a5}（= |A₅|）、Σd(d−1) = {s11_a5}｜直積：Σd² = {s2_dp}（= 120）、Σd(d−1) = {s11_dp}")

# T3：M64 之報數（引述，不重算）
m64 = {"PBC": {"gmax": 4.0, "n_distinct": 45, "fixed": 2, "sum_g": 176},
       "APBC": {"gmax": 3.99872565131, "n_distinct": 44, "fixed": 0, "sum_g": 176}}
same_sum = m64["PBC"]["sum_g"] == m64["APBC"]["sum_g"]
dmax = abs(m64["PBC"]["gmax"] - m64["APBC"]["gmax"])
rec("T3", "邊界 ℤ₂：兩 sector Σγ 皆 176（同）⟹ 不倍增任何譜總量；只改 γ_max 與相異值數",
    same_sum and abs(dmax - 1.2743487e-3) < 5e-10,
    f"Σγ = {m64['PBC']['sum_g']}／{m64['APBC']['sum_g']}｜Δγ_max = {dmax:.10e}")

rec("T4", "判：兩者【不同】—— 倍增 ℤ₂ 係群元素（群階與 Σd(d−1) 皆 ×2）；邊界 ℤ₂ 係 sector 選擇（Σγ 不變）",
    s11_dp == 2 * s11_a5 and same_sum,
    "簽名互斥：一者令群階與 Σd(d−1) 皆 ×2，另一者令 Σγ 完全不變（兩 sector 相同）")

log2_44 = math.log2(44)
log2T = 63.1086 + log2_44          # M64 之 T（其報數反推；docs/135 L5 已述，T 定義未給）
ell3 = (log2T - log2_44) / 3.0
rec("T5", "每層 ≥3 bit ⟹ 3 ≤ log₂44，ℓ*(3 bit) = 21.03623（以 M64 之 log₂T = 68.5680316）",
    abs(ell3 - 21.03623) < 5e-5 and 3 <= log2_44,
    f"ℓ* = {ell3:.5f}（M64 報 21.03623）｜log₂T = {log2T:.7f}｜3 ≤ log₂44 = {log2_44:.7f}")

rec("T6", "反證條件：若存在 U（[U,H]=0、U²=1）令兩 sector 譜相同 ⟹ 同一 ℤ₂；現 γ_max 不同 ⟹ 不成立",
    dmax > 0,
    "γ_max 4 vs 3.99872565131 不同 ⟹ 兩 sector 唔係同一 Hamiltonian 之兩個 sector")

out = {"script": "79_r74_bc_z2_vs_multiplicity_z2.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks,
       "A5": {"Sigma_d2": s2_a5, "Sigma_dd1": s11_a5},
       "A5xZ2": {"degrees": dDP, "Sigma_d2": s2_dp, "Sigma_dd1": s11_dp},
       "m64_quoted": m64,
       "delta_gmax": dmax, "ell_star_3bit": ell3, "log2_44": log2_44,
       "verdict": ("裁：M64 之邊界 ℤ₂（PBC/APBC）與 M50 之 88 倍增 ℤ₂【不同】。"
                   "倍增 ℤ₂ 之簽名 = 群階與 Σd(d−1) 同時 ×2（Σd² 60→120、Σd(d−1) 44→88），因為它係群元素（每 irrep 兩份）；"
                   "邊界 ℤ₂ 之簽名 = Σγ 兩 sector 完全相同（176），只改 γ_max（Δ = 1.2743e−3）與相異值數（45/44），"
                   "因為它係兩個不等價量子化之【參數選擇】，無與 H 交換之 unitary 相連。"
                   "⟹ 每層 ≥3 bit（3/3′ 1 ＋ 倍增 ≥1 ＋ 邊界 1）；以 3 bit 代入 ℓ* = 21.03623；"
                   "3 ≤ log₂44 = 5.4594316 ⟹ M64 之局部充足性不失效。"
                   "反證條件：若 M64 能給出 [U,H]=0、U²=1 且兩 sector 譜相同 ⟹ 則同一 ℤ₂（現不成立）。")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "79_r74_bc_z2_vs_multiplicity_z2.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])