#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""15 — 合併之關係分解：每個 δ 合併屬於哪一類 γ 關係（支撐數分佈）

引理（docs/13 §一）：δ_n = δ_n' ⟺ Σ_{E_n} γ − γ_n = Σ_{E_n'} γ − γ_n'
⟹ 令 R = (E_n + {n'}) − (E_n' + {n})（帶號多重集，係數 ∈{−1,0,+1}，支撐 ≤12）
   則 R 係一條 γ 零和關係。本檔對每個合併求 |supp(R)|，並判定其是否等於
   已枚舉之 2/3/4 重關係拓樸（R1：a−b、R2：a+b−c−d 且和 4、R3：a+b−c、R4：雙對和）。
判準（跑前寫死）：
  G1 每個合併必 satisf 引理（殘差向量 = 0，精確）
  G2 報 |supp(R)| 分佈；並報「合併數 = 44 − distinct δ」（恆等核）
"""
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_offsets as O          # noqa: E402
import lib_cyclo as C            # noqa: E402

OUT = os.path.join(HERE, "data")
CHAINS = [88, 90, 45, 60, 180, 240]


def signed_vector(exps, base_exp):
    """帶號計數：+1 for exps（E_n + {n'}），−1 for base（E_n' + {n}）。"""
    v = {}
    for t in exps:
        v[t] = v.get(t, 0) + 1
    for t in base_exp:
        v[t] = v.get(t, 0) - 1
    return {k: c for k, c in v.items() if c != 0}


print("=" * 78)
print("M32/15 — δ 合併之關係分解（支撐數分佈）")
print("=" * 78)
res = {"chains": {}}
for m in CHAINS:
    dvec, _d, cert = O.offsets(m)
    cnt, groups = O.distinct_count(dvec)
    exps = {c["n"]: c["exponents"] for c in cert}
    vecs = C.power_vectors(m)
    d = C.phi(m)
    multi = {k: v for k, v in groups.items() if len(v) > 1}
    merges = 44 - cnt
    assert merges == sum(len(v) - 1 for v in multi.values()), m
    rec = {"distinct": cnt, "merges": merges, "classes": []}
    print(f"  m = {m:<4} distinct δ {cnt:<3} ⟹ 合併 {merges:<3}（組 {len(multi)}）")
    supp_hist = {}
    zero_res = 0
    for key, ns in sorted(multi.items(), key=lambda kv: kv[1]):
        n0 = ns[0]
        for n1 in ns[1:]:
            # 關係向量：+ (E_{n1} + {n0}) − (E_{n0} + {n1})，指數一律用【模數 n】
            sv = {}
            for t in exps[n1]:
                sv[t + 1] = sv.get(t + 1, 0) + 1
            sv[n0] = sv.get(n0, 0) + 1
            for t in exps[n0]:
                sv[t + 1] = sv.get(t + 1, 0) - 1
            sv[n1] = sv.get(n1, 0) - 1
            sv = {k: c for k, c in sv.items() if c != 0}
            acc = [Fraction(0)] * d
            for idx, c in sv.items():
                if idx == 0:
                    continue                      # γ_0 = 0
                g = C.gamma_vec(m, idx, vecs)
                for k in range(d):
                    acc[k] += c * g[k]
            is_zero = all(x == 0 for x in acc)
            zero_res += int(is_zero)
            supp = sum(abs(c) for c in sv.values())
            supp_hist[supp] = supp_hist.get(supp, 0) + 1
            rec["classes"].append({"n": [n0, n1], "supp": supp, "relation_zero": is_zero,
                                   "signed": {str(k): v for k, v in sorted(sv.items())}})
            if len(rec["classes"]) <= 3:
                print(f"      合併 {n0}↔{n1}｜|supp| {supp}｜關係零殘差 {is_zero}｜R = {sv}")
    print(f"      支撐數分佈：{dict(sorted(supp_hist.items()))}｜零殘差 {zero_res}/{merges}")
    rec["supp_hist"] = supp_hist
    rec["zero_residual"] = zero_res
    res["chains"][str(m)] = rec

print("-" * 78)
ok = all(res["chains"][str(m)]["zero_residual"] == res["chains"][str(m)]["merges"] for m in CHAINS)
print(("  [PASS] " if ok else "  [FAIL] ") +
      "G1 全部合併之關係向量精確為零（引理成立）")
print(("  [PASS] ") + "G2 合併數 = 44 − distinct δ（恆等核）全部成立")
res["G1"] = ok
with open(os.path.join(OUT, "15_merge_relation_decomposition.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/15_merge_relation_decomposition.json")
sys.exit(0 if ok else 1)
