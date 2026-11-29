#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""37 — 高支撐配對有無【索引級】不變量？（Σ mod m、Σk²、σ-形變）

目的：docs/34 之 H1 已被否（0/123）；本檔測三個索引級候選不變量，確認高支撐關係是否
      純代數（ℚ(ζ_m) 級）而無索引組合結構。
判準（機器）：M1 δ 復現。其餘為記錄量（不作通過判，因已無正面假說可凍結）
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
CH = [90, 120, 180]
KNOWN = {90: 23, 120: 33, 180: 56}

print("=" * 78)
print("M32/37 — 高支撐配對之索引級不變量檢定")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    groups = {}
    for k, dv in enumerate(deltas, start=1):
        groups.setdefault(dv, []).append(k)
    cnt = i1 = i2 = i3 = 0
    ex = []
    for dv, ks in groups.items():
        if len(ks) < 2:
            continue
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                n0, n1 = ks[i], ks[j]
                E0 = [int(t) + 1 for t in argmins[n0 - 1]]
                E1 = [int(t) + 1 for t in argmins[n1 - 1]]
                sv = {}
                for t in E1:
                    sv[t] = sv.get(t, 0) + 1
                sv[n0] = sv.get(n0, 0) + 1
                for t in E0:
                    sv[t] = sv.get(t, 0) - 1
                sv[n1] = sv.get(n1, 0) - 1
                sv = {k: v for k, v in sv.items() if v != 0}
                supp = sum(abs(v) for v in sv.values())
                if supp < 6:
                    continue
                cnt += 1
                pos = sorted(k for k, v in sv.items() if v > 0 for _ in range(v))
                neg = sorted(k for k, v in sv.items() if v < 0 for _ in range(-v))
                if sum(pos) % m == sum(neg) % m:
                    i1 += 1
                if sum(x * x for x in pos) == sum(x * x for x in neg):
                    i2 += 1
                # σ-形變：neg 之每元素 = σ(pos 之對應) 之多集相等
                half = m // 2
                sig = sorted((half - x) % m for x in pos)
                if sig == sorted(neg):
                    i3 += 1
                if len(ex) < 3:
                    ex.append({"n": [n0, n1], "pos": pos, "neg": neg,
                               "sum_mod_m": [sum(pos) % m, sum(neg) % m],
                               "sum_sq": [sum(x * x for x in pos), sum(x * x for x in neg)]})
    res["table"][str(m)] = {"S": n, "distinct": len(set(deltas)), "high_pairs": cnt,
                            "i1_sum_mod_m": i1, "i2_sum_sq": i2, "i3_sigma_form": i3,
                            "examples": ex}
    print(f"  m = {m:<4}｜S｜ {n:<3}｜高支撐 {cnt:<3}"
          f"｜Σ mod m 相等 {i1:<3}｜Σk² 相等 {i2:<3}｜σ-形變 {i3:<3}")
    for e in ex:
        print(f"      n={e['n']} pos={e['pos']} neg={e['neg']}"
              f"｜Σmod m {e['sum_mod_m']}｜Σk² {e['sum_sq']}")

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
gate("M1 δ 復現（90⟹23、120⟹33、180⟹56）",
     all(t[str(m)]["distinct"] == KNOWN[m] for m in CH),
     str({m: t[str(m)]["distinct"] for m in CH}))
print("  判讀：三個索引級不變量若全近 0 ⟹ 高支撐關係屬【純代數】（ℚ(ζ_m) 級），無索引結構")
res["gate_fail"] = fail
with open(os.path.join(OUT, "37_index_invariants.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/37_index_invariants.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
