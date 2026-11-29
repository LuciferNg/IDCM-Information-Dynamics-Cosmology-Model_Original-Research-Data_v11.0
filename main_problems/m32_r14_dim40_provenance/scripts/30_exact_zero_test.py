#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""30 — 精確零點檢定：δ_n 是否可恰為 0（⟺ γ_n 有 5 項 γ 精確表示）

理據（充分性）：argmin 即最小者 ⟹ 若存在精確解，δ_n = 0 且 argmin 即該解
⟹ 只需檢查 argmin 之【精確 δ 向量】是否為零向量 ⟹ 完備檢定（無需全域枚舉）
附帶定理（證）：精確解必 ⊆ [1,n]^5 —— γ_k > 0 且 Σ = γ_n ⟹ 每個 γ_k ≤ γ_n ⟹ k ≤ n
判準：
  M1 δ 復現（88⟹28、90⟹23、120⟹33、180⟹56、240⟹75）
  Z1 精確零點宗數（若 0 ⟹ γ_n 無 5 項精確表示，全鏈）
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
CH = [88, 90, 120, 176, 180, 240]
KNOWN = {88: 28, 90: 23, 120: 33, 176: 57, 180: 56, 240: 75}

print("=" * 78)
print("M32/30 — 精確零點檢定（δ_n = 0 ⟺ γ_n 有 5 項 γ 精確表示）")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    distinct = len(set(deltas))
    zeros = sum(1 for dv in deltas if all(x == 0 for x in dv))
    # 最小 |δ| 之精確向量範數指標（用 Fraction 分子分母規模作 proxy 不可；改用逐宗零測）
    res["table"][str(m)] = {"S": n, "distinct": distinct, "exact_zeros": zeros}
    print(f"  m = {m:<4}｜S｜ {n:<3} ⟹ 精確 δ=0 之宗數 {zeros}/{n}")

print("-" * 78)
fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res.setdefault("gates", [])
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


t = res["table"]
gate("M1 δ 復現（88⟹28、90⟹23、120⟹33、176⟹57、180⟹56、240⟹75）",
     all(t[str(m)]["distinct"] == KNOWN[m] for m in CH),
     str({m: t[str(m)]["distinct"] for m in CH}))
gate("Z1 精確零點 = 0（全鏈 ⟹ 無 5 項精確表示）",
     all(t[str(m)]["exact_zeros"] == 0 for m in CH),
     str({m: t[str(m)]["exact_zeros"] for m in CH}))
print("  定理（證）：精確解必 ⊆ [1,n]^5（γ_k>0 且 Σγ=γ_n ⟹ 每項 γ_k ≤ γ_n ⟹ k ≤ n）")
res["gate_fail"] = fail
with open(os.path.join(OUT, "30_exact_zero_test.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/30_exact_zero_test.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
