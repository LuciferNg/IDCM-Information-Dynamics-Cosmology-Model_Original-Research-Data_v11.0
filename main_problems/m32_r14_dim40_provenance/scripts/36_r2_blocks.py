#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""36 — MX8／MX12：高支撐配對 = 多個 R2 區塊之積？（預言凍結 docs/34）

關係向量 sv = +（E_{n'} + {n}）−（E_n + {n'}）
H1：sv 可分解為 R2 區塊（每塊 2 正 + 2 負，正側互為 σ、負側互為 σ）
H2：t = supp/4（容許一個 σ-對索引交換殘項）
"""
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402
import lib_cyclo as C            # noqa: E402

OUT = os.path.join(HERE, "data")
CH = [90, 120, 180]
KNOWN = {90: 23, 120: 33, 180: 56}


def is_partner(a, b, m):
    return ((a + b) % m) == (m // 2) % m


def try_blocks(pos, neg, m):
    """回溯：pos/neg 各為整數多重集；回傳 (bool, 用掉之塊數)"""
    if not pos and not neg:
        return True, 0
    if len(pos) < 2 or len(neg) < 2:
        return False, 0
    # 取 pos[0]，配其 σ 伴侶
    a = pos[0]
    pa = (m // 2 - a) % m
    if pa not in pos[1:]:
        return False, 0
    idx = pos[1:].index(pa)
    pos2 = list(pos[1:])
    pos2.pop(idx)
    # neg 側任取兩互為 σ 者
    for i in range(len(neg)):
        for j in range(i + 1, len(neg)):
            if is_partner(neg[i], neg[j], m):
                neg2 = [neg[t] for t in range(len(neg)) if t not in (i, j)]
                ok, cnt = try_blocks(pos2, neg2, m)
                if ok:
                    return True, cnt + 1
    return False, 0


print("=" * 78)
print("M32/36 — 高支撐配對之 R2 區塊分解")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    vecs = C.power_vectors(m)
    d = C.phi(m)
    gvec = {k: C.gamma_vec(m, k, vecs) for k in range(1, n + 1)}
    groups = {}
    for k, dv in enumerate(deltas, start=1):
        groups.setdefault(dv, []).append(k)
    stats = {"high_pairs": 0, "block_ok": 0, "block_fail": 0, "supp_hist": {}, "t_hist": {}}
    fails = []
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
                stats["high_pairs"] += 1
                stats["supp_hist"][supp] = stats["supp_hist"].get(supp, 0) + 1
                pos = sorted(k for k, v in sv.items() if v > 0 for _ in range(v))
                neg = sorted(k for k, v in sv.items() if v < 0 for _ in range(-v))
                ok, t = try_blocks(pos, neg, m)
                if ok:
                    stats["block_ok"] += 1
                    stats["t_hist"][t] = stats["t_hist"].get(t, 0) + 1
                else:
                    stats["block_fail"] += 1
                    if len(fails) < 3:
                        fails.append({"n": [n0, n1], "supp": supp,
                                      "pos": pos, "neg": neg})
    res["table"][str(m)] = {"S": n, "distinct_delta": len(set(deltas)), **stats,
                            "fail_examples": fails}
    print(f"  m = {m:<4}｜S｜ {n:<3}｜高支撐配對 {stats['high_pairs']:<3}"
          f"｜R2 區塊可分 {stats['block_ok']:<3}｜不可分 {stats['block_fail']:<3}"
          f"｜支撐分佈 {dict(sorted(stats['supp_hist'].items()))}｜t {dict(sorted(stats['t_hist'].items()))}")
    for f in fails:
        print(f"      反例：n={f['n']} supp={f['supp']} pos={f['pos']} neg={f['neg']}")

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
     all(t[str(m)]["distinct_delta"] == KNOWN[m] for m in CH),
     str({m: t[str(m)]["distinct_delta"] for m in CH}))
gate("H1 全部高支撐配對可分解為 R2 區塊",
     all(t[str(m)]["block_fail"] == 0 for m in CH),
     str({m: (t[str(m)]["block_ok"], t[str(m)]["high_pairs"]) for m in CH}),
     kind="prediction")

print("-" * 78)
print("  註：H1 成立 ⟹ 高支撐通道 = 多個 R2 恆等之同時交換（非新關係族）")
res["gate_fail"] = fail
with open(os.path.join(OUT, "36_r2_blocks.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/36_r2_blocks.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
