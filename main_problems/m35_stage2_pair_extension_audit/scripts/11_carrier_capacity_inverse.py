#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/11 — 反問題：邊種載體容量 ≥ 味需求（14.077 bit；或 15 bit ＋1 連續錨）？
產物: data/11_carrier_capacity_inverse.json

方法：對 IDCM 現有詞彙逐個算 log₂ 容量，找【最小 arity】與【已存在物件】
"""
import json
import os
from math import comb, log2

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

NEED = 14.077
NEED15 = 15.0

def cap(n, k):
    return log2(comb(n, k))

rows = []
for k in range(2, 7):
    c44 = comb(44, k)
    c88 = comb(88, k)
    rows.append({"arity": k, "C44": c44, "bits44": round(cap(44, k), 6),
                 "C88": c88, "bits88": round(cap(88, k), 6),
                 "clears_14.077_on_44": cap(44, k) >= NEED,
                 "clears_15_on_44": cap(44, k) >= NEED15})

w_total = 667920
misc = [
    {"object": "946 價對（階2, 44 模）", "count": 946, "bits": round(log2(946), 6)},
    {"object": "價對 × 2 扇區", "count": 946 * 2, "bits": round(log2(946 * 2), 6)},
    {"object": "價對 × 43 類", "count": 946 * 43, "bits": round(log2(946 * 43), 6)},
    {"object": "價對 × 2 × 5 orbit", "count": 946 * 2 * 5, "bits": round(log2(946 * 2 * 5), 6)},
    {"object": "四腿頂點 W（去重）", "count": w_total, "bits": round(log2(w_total), 6)},
    {"object": "44 模 × 30 等價實現", "count": 44 * 30, "bits": round(log2(44 * 30), 6)},
]

# 最小 arity（44 模）令容量 ≥ 需求
min_k = next(k for k in range(2, 21) if cap(44, k) >= NEED)
min_k15 = next(k for k in range(2, 21) if cap(44, k) >= NEED15)

# 若改用「階2」而要保持容量 ≥ 需求，需要幾多模？
n_need = next(n for n in range(45, 400) if log2(comb(n, 2)) >= NEED)

rep = {
    "need_bits": NEED,
    "need_15": NEED15,
    "two_pow_need": round(2 ** NEED, 1),
    "min_arity_on_44_modes": min_k,
    "min_arity_on_44_modes_for_15bit": min_k15,
    "modes_needed_if_stay_arity2": n_need,
    "combination_table": rows,
    "misc_objects": misc,
    "verdict": (
        f"① 44 模下最小可載 arity = {min_k}（C(44,{min_k}) = {comb(44,min_k)} ⟹ {round(cap(44,min_k),4)} bit ≥ 14.077）"
        f"；arity 3 不足（{round(cap(44,3),4)} bit，短 {round(NEED-cap(44,3),4)}）。"
        f"② 若堅持階2，需要 {n_need} 個模（現有 44）⟹ 需把載體由 44 擴至 {n_need}。"
        f"③ 15 bit 需 arity ≥ {min_k15}。"
        f"④ IDCM 已有階4 物件：四腿頂點 W，667,920 去重態 = {round(log2(667920),4)} bit ⟹ 容量【已足】。"
        "⟹ 反問題答案：宇宙唔需要新維度；需要嘅係把味【接上階4支撐】，而該支撐已存在；"
        "缺者係耦合力（D1∧D2∧D3），非容量。"
    ),
}

with open(os.path.join(OUT, "11_carrier_capacity_inverse.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== M35 scripts/11 — 反問題：甚麼載體可載 14.077 bit？ ===")
print(f"需求 14.077 bit ⟹ 需 ≥ {2**NEED:.0f} 個離散態；15 bit ⟹ ≥ {2**NEED15:.0f}")
print("\n[44 模／88 站 各 arity 容量]")
print(f"{'k':>2} {'C(44,k)':>12} {'bits44':>9} {'C(88,k)':>14} {'bits88':>9}  清 14.077?")
for r in rows:
    print(f"{r['arity']:>2} {r['C44']:>12} {r['bits44']:>9} {r['C88']:>14} {r['bits88']:>9}  {r['clears_14.077_on_44']}")
print("\n[其他已存在物件]")
for m in misc:
    print(f"  {m['object']:26s} {m['count']:>10} ⟹ {m['bits']} bit")
print(f"\n最小 arity（44 模）= {min_k}；15 bit 需 arity ≥ {min_k15}；若守階2 需 {n_need} 模")
print(f"判：{rep['verdict']}")
print(f"data -> {os.path.join(OUT,'11_carrier_capacity_inverse.json')}")