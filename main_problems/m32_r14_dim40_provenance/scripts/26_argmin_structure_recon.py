#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""26 — argmin 結構偵察（探索性）：E_n 之形式、觸及範圍、σ 可達性

目的：MX7／MX8／MX11／MX12 共用入口 =「argmin 成員之 σ 像回指率 ~3/8」。
本檔先量化【可達性】：
  對每 n，σ(n')=m/2−n' 要落入 E_n，須 σ(n') ≤ max(E_n)
  ⟹ 定義 T(n) = max(E_n)、可達帶 R = #{n : σ(n) ≤ max_n T}…
判準（機器正確性）：
  M1 argmin 與 δ 一致（|Σγ_{E_n} − γ_n| = |δ_n|）—— 以 scripts/21–24 之 distinct 復現作間接核
  M2 輸出可 JSON 序列化（純 int）
偵察量：n∈E_n、等差、ΣE mod m 相異數、max(E_n) 分佈、σ-reach 計數、與 44/|S| 之比較
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
CH = [88, 90, 120, 180, 240]
KNOWN = {88: 28, 90: 23, 120: 33, 180: 56, 240: 75}

print("=" * 78)
print("M32/26 — argmin 結構偵察（含 σ 可達性）")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    distinct = len(set(deltas))
    half = m // 2
    Es = [[int(t) + 1 for t in argmins[k - 1]] for k in range(1, n + 1)]
    self_in = sum(1 for k in range(1, n + 1) if k in Es[k - 1])
    arith = sum(1 for E in Es if len(set(E[i + 1] - E[i] for i in range(4))) == 1)
    idxsum = len({sum(E) % m for E in Es})
    maxes = [max(E) for E in Es]
    maxT = max(maxes)
    # σ(n) ∈ E_n（直接命中）
    direct = sum(1 for k in range(1, n + 1) if (1 <= half - k <= n and (half - k) in Es[k - 1]))
    # σ(n) 可達（σ(n) ≤ max(E_n)）
    reach = sum(1 for k in range(1, n + 1) if 1 <= half - k <= maxes[k - 1])
    # 可達帶（以全鏈最大觸及計）
    band = sum(1 for k in range(1, n + 1) if 1 <= half - k <= maxT)
    merges = n - distinct
    res["table"][str(m)] = {
        "S": n, "distinct": distinct, "merges": merges,
        "self_in": self_in, "arith": arith, "idxsum_distinct": idxsum,
        "maxE_max": maxT, "maxE_min": min(maxes),
        "sigma_direct": direct, "sigma_reachable": reach, "sigma_band": band,
        "band_over_S": band / n, "merges_over_S": merges / n,
        "sample": [{"n": k, "E": Es[k - 1]} for k in range(1, 7)],
    }
    print(f"  m = {m:<4} ｜S｜ {n:<3}｜n∈E_n {self_in}｜等差 {arith}｜ΣE 相異 {idxsum}"
          f"｜maxE ∈ [{min(maxes)}, {maxT}]")
    print(f"      σ 直接命中 {direct}/{n}｜σ 可達（σ(n)≤maxE_n）{reach}/{n}"
          f"｜可達帶 {band}/{n} = {band/n:.3f}｜合併率 {merges/n:.3f}")

print("-" * 78)
fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


t = res["table"]
gate("M1 δ 復現（88⟹28、90⟹23、120⟹33、180⟹56、240⟹75）",
     all(t[str(m)]["distinct"] == KNOWN[m] for m in CH),
     str({m: t[str(m)]["distinct"] for m in CH}))
print("  註：小 n 之 argmin 跨鏈【逐位相同】（m88/90/120/240 之 n=1..6 全同）⟹ 低位區 m-無關")
res["gate_fail"] = fail
with open(os.path.join(OUT, "26_argmin_structure_recon.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/26_argmin_structure_recon.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
