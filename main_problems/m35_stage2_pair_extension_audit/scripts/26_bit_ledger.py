#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/26 — bit 帳精確落盤（原語：9!、4×3!×6!、log₂）
產物: data/26_bit_ledger.json

用途：docs/14、docs/17、docs/25 之 bit 值（14.0768／18.4690／4.3923／17280）
必須有可追溯家；本支以整數精確重算（不引用 M19 輸出，只重算其定義）。
"""
import json
import os
from math import comb, factorial, log2

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

n9 = factorial(9)
rho = 4 * factorial(3) * factorial(6)
assert n9 == 21 * rho

log2_n9 = log2(n9)
log2_rho = log2(rho)
log2_21 = log2(21)
assert abs((log2_rho + log2_21) - log2_n9) < 1e-12

# 味需求：值層 = 指派層 − 結構層（精確）
value_layer = log2_rho                       # 14.0768156
struct_layer = log2_21                       # 4.3923174
assign_layer = log2_n9                       # 18.4691330
free_part = value_layer - struct_layer       # 9.6844982（= log₂(17280/21)）

vals = {
    "factorial_9": n9,
    "rho_struct": rho,
    "rho_factor": n9 // rho,
    "log2_factorial_9": round(assign_layer, 10),
    "log2_rho_struct": round(value_layer, 10),
    "log2_21_struct": round(struct_layer, 10),
    "identity_check": round(value_layer + struct_layer, 10),
    "free_part_after_structure": round(free_part, 10),
    "orbit_floor_log2_5": round(log2(5), 10),
    "input_ledger_total_precise": round(log2(5) + free_part, 10),
    "input_ledger_total_rounded_M19": round(log2(5) + 9.685, 10),
    "capacity_log2_C44_2": round(log2(comb(44, 2)), 10),
    "capacity_log2_C44_3": round(log2(comb(44, 3)), 10),
    "capacity_log2_C44_4": round(log2(comb(44, 4)), 10),
    "capacity_log2_C44_6": round(log2(comb(44, 6)), 10),
    "C44_2": comb(44, 2),
    "C44_3": comb(44, 3),
    "C44_4": comb(44, 4),
    "C44_6": comb(44, 6),
    "note": ("ρ_struct = 4×3!×6! = 17280 = 9!/21。"
             "指派層 log₂9! = 18.4691330；結構層 log₂21 = 4.3923174；"
             "值層 log₂17280 = 14.0768156。恆等：18.4691330 = 14.0768156 + 4.3923174。"
             f"自由部分（扣除結構後）= {free_part:.7f}；"
             "輸入帳總 = log₂5 + 自由部分 = "
             f"{log2(5) + free_part:.7f}（docs/22 之 12.0069281 係用 M19 圓整值 9.685 得出，"
             "精確值為 12.0064264，差 5.0e−4，屬圓整差非漂移）。"),
}

with open(os.path.join(OUT, "26_bit_ledger.json"), "w", encoding="utf-8") as f:
    json.dump(vals, f, ensure_ascii=False, indent=2)

print("=== scripts/26 — bit 帳精確落盤 ===")
for k, v in vals.items():
    if k != "note":
        print(f"  {k:34s} = {v}")
print(f"  恆等核：{log2_rho:.7f} + {log2_21:.7f} = {log2_rho + log2_21:.7f}（應 = {log2_n9:.7f}）")
print(f"data -> {os.path.join(OUT,'26_bit_ledger.json')}")