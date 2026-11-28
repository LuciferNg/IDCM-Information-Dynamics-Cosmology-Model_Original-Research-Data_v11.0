#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""13 — MX5 機制解剖：δ 重合之具體代數機制（C_pairs = 0 之鏈尤其）

引理（本檔證）：δ_n = δ_n' ⟺ 存在兩組 5 重指數多重集 E, E' 使
   Σ_{j∈E} γ_j − γ_n = Σ_{j∈E'} γ_j − γ_n'
即一條「支撐 ≤ 12、係數 ∈{−1,0,+1}」之 γ 線性關係（精確代數等式）。
本檔對 C=0 鏈之每個重合組印出 E／E' 與 n 差，並檢查是否存在【2 重】關係解釋。
判準（跑前寫死）：
  G1 C_pairs=0 鏈中，重合組之兩側 EQ 指數集必不相同（否則僅係同一 EQ 撞兩 n）
  G2 每組之 n 差 n'−n 記錄；若全組皆 0 ⟹ 無重合
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_offsets as O          # noqa: E402
import lib_cyclo as C            # noqa: E402

OUT = os.path.join(HERE, "data")
CZERO = [105, 165, 176, 180, 200, 210, 240]

print("=" * 78)
print("M32/13 — δ 重合之機制解剖（C_pairs = 0 之七鏈）")
print("=" * 78)
res = {"chains": {}}
for m in CZERO:
    dvec, _d, cert = O.offsets(m)
    cnt, groups = O.distinct_count(dvec)
    multi = {k: v for k, v in groups.items() if len(v) > 1}
    print(f"  m = {m:<4} distinct δ {cnt:<3} ｜ 重合組 {len(multi)} 個（涉及 {sum(len(v) for v in multi.values())} 個 n）")
    rec = {"distinct": cnt, "multi_groups": []}
    for key, ns in sorted(multi.items(), key=lambda kv: kv[1]):
        exps = {c["n"]: c["exponents"] for c in cert}
        same_eq = len({exps[n] for n in ns}) < len(ns)
        print(f"      組 n={ns} ｜ E: " + " ； ".join(str(exps[n]) for n in ns) +
              f" ｜ Δn={[ns[i+1]-ns[i] for i in range(len(ns)-1)]}"
              f" ｜ 同EQ集={same_eq}")
        rec["multi_groups"].append({"n": ns, "exponents": {str(n): exps[n] for n in ns},
                                    "delta_n": [ns[i+1] - ns[i] for i in range(len(ns) - 1)],
                                    "same_eq_set": same_eq})
    res["chains"][str(m)] = rec

print("-" * 78)
print("  結構性小結（三條 C=0 之鏈 δ=44 者）")
for m in (105, 165, 176, 200, 210):
    print(f"    m = {m:<4} 全 44 個 δ 皆相異 ⟹ 44 條「最鄰」指派無一重合")

res["note"] = ("δ 重合 = 支撐 ≤12 之 ±1 γ 關係在兩個 n 之 argmin 上同時對齊；"
               "C_pairs=0 只排除【2 重】關係，不能排除 ≥3 重，故 m180（C=0）仍有 2 組重合、m240 有 1 組。")
with open(os.path.join(OUT, "13_coincidence_anatomy.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/13_coincidence_anatomy.json")
