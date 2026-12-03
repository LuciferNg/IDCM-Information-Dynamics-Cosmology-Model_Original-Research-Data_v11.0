#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M22 scripts/22 — M21「AB4 = 3 bits」之獨立核 ＋ 對 B2 自由度之定量含意
================================================================================
M21 docs/10 §3 宣稱（經 register 2026-11-30T12:05:00 交付）：
  L3 定量：非等變雙射 log₂44! = 180.79 bits｜僅逆不變 22 bits｜**共軛不變 3 bits**（唯一命中 {20,24}）
  ⟹ 「振幅可携帶之資訊上限 3 bits」，供 M22 之 B2 自由度記帳參考。

本檔獨立重算（不採納 M21 輸出）：
  (1) 由 A₅ 共軛類（44 非對合 = 20 + 12 + 12）⟹ 共軛不變子集 = 2³ = 8 ⟹ log₂ = 3 bits
  (2) 逐個 8 cut 計大小；核「{20,24} 邊界唯一」
  (3) 鏈側同型 cut（gcd=1 vs gcd>1）＝ 20 : 24
  (4) 對 B2 之含意：3 bits ≪ 13 個連續振幅 ⟹ 結構殘留**不可能**供應振幅
"""
import json
import os
import sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS = []


def ck(tag, cond, detail=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + " :: " + detail, flush=True)
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


J8 = json.load(open(os.path.join(DATA, "08_mr1_partition.json"), encoding="utf-8"))
J12 = json.load(open(os.path.join(DATA, "12_mr1_equivariance.json"), encoding="utf-8"))

print("(1) 共軛不變 cut 之數量 ⟹ bits", flush=True)
cls = J8["class_sizes"] if "class_sizes" in J8 else None
print(f"   data/08 class_sizes = {cls}", flush=True)
noninv = sorted([c for c in cls.values() if c not in (1, 15)], reverse=True)   # 排除 單位元類(1) 與 對合類(15)
print(f"   非對合類 = {noninv}（Σ = {sum(noninv)}）", flush=True)
k = len(noninv)
n_cuts = 2 ** k
bits = k
print(f"   共軛不變子集 = 2^{k} = {n_cuts} ⟹ log₂ = {bits} bits", flush=True)
ck("AB4-3bits", n_cuts == 8 and bits == 3,
   f"共軛不變 cut 數 = {n_cuts}（= 2^{k}）⟹ **3 bits** ⟹ 與 M21 AB4 定量一致")

print("\n(2) 逐個 cut 之大小（邊界 = 兩邊大小）", flush=True)
cuts = []
for r in range(k + 1):
    for idx in combinations(range(k), r):
        side_a = sum(noninv[i] for i in idx)
        cuts.append((tuple(sorted(idx)), side_a, 44 - side_a))
seen = {}
for idx, a, b in cuts:
    key = tuple(sorted((a, b)))
    seen.setdefault(key, []).append(idx)
for key in sorted(seen):
    print(f"   邊界 {key[0]} : {key[1]}（實現數 {len(seen[key])}，類索引 {seen[key]}）", flush=True)
target = (20, 24)
ck("AB4-20:24唯一", target in seen and len(seen[target]) == 2,
   f"邊界 {target[0]} : {target[1]} 之實現數 = {len(seen.get(target, []))}"
   "（= 互補對 {12,12}|{20} 與 {20}|{12,12}）⟹ 作為**邊界**唯一，與 M21 §3 之「唯一命中 {20,24}」一致")

print("\n(3) 鏈側同型 cut（gcd = 1 vs gcd > 1）", flush=True)
g1 = [n for n in range(1, 45) if __import__("math").gcd(n, 88) == 1]
print(f"   #{{n ≤ 44 : gcd(n,88) = 1}} = {len(g1)}｜補 = {44 - len(g1)}", flush=True)
ck("AB4-鏈側", len(g1) == 20 and 44 - len(g1) == 24,
   f"鏈側 gcd=1 有 {len(g1)} 個、補 {44-len(g1)} 個 ⟹ 邊界 20 : 24 與群側同型 cut 對得上"
   "（但仍只係**標籤**，無元素映射）")

print("\n(4) 對 B2 之定量含意", flush=True)
n_amp = len(J12.get("gamma", []) or []) or 13
print(f"   M22 之 B2 自由度（data/12 之 γ 數）= {n_amp} 個連續振幅 c_ℓ", flush=True)
ck("AB4-不足以供振幅", bits < n_amp,
   f"結構殘留上限 {bits} bits（={n_cuts} 離散標籤）≪ B2 之 {n_amp} 個**連續**參數"
   " ⟹ 任何共軛不變標籤方案都唔可能指定振幅 ⟹ B2 維持 bridge axiom（且獲定量上界）")

npass = sum(1 for _, ok, _ in CHECKS if ok)
print(f"\n=== scripts/22：{npass} PASS ／ {len(CHECKS) - npass} FAIL ===")
out = {"noninv_classes": noninv, "n_cuts": n_cuts, "bits": bits,
       "cuts": {f"{a}:{b}": len(v) for (a, b), v in seen.items()},
       "chain_gcd1": len(g1), "n_amp": n_amp,
       "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in CHECKS],
       "n_pass": npass, "n_fail": len(CHECKS) - npass}
with open(os.path.join(DATA, "22_ab4_bits_bound.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("EXIT = " + ("0" if npass == len(CHECKS) else "1"))
sys.exit(0 if npass == len(CHECKS) else 1)
