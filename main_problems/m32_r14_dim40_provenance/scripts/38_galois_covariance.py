#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""38 — argmin 之 Galois 協變性檢定（預言凍結 docs/36）

φ_a(k) = min(a·k mod m, m − a·k mod m) ∈ [1, ⌊m/2⌋]
協變：E_{φ_a(n)} = φ_a(E_n) 作為多重集（逐 n 檢）
"""
import json
import os
import sys
from math import gcd

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
CH = [88, 90, 120]
KNOWN = {88: 28, 90: 23, 120: 33}


def phia(k, a, m):
    r = (a * k) % m
    r = min(r, m - r)
    return r if r >= 1 else None   # r = 0 表示 m | a·k（無對應）


print("=" * 78)
print("M32/38 — argmin 之 Galois 協變性")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    half = m // 2
    E = {k: tuple(sorted(int(t) + 1 for t in argmins[k - 1])) for k in range(1, n + 1)}
    units = [a for a in range(2, m) if gcd(a, m) == 1 and a != m - 1]   # 排除 a ≡ −1（trivial）
    rows = []
    best = (0, None)
    for a in units:
        hit = tot = 0
        for k in range(1, n + 1):
            tgt = phia(k, a, m)
            if tgt is None or tgt > half:
                continue
            img = [phia(x, a, m) for x in E[k]]
            if any(v is None for v in img):
                continue
            tot += 1
            if tuple(sorted(img)) == E[tgt]:
                hit += 1
        if tot:
            rate = hit / tot
            rows.append((a, hit, tot, rate))
            if rate > best[0]:
                best = (rate, a)
    rows.sort(key=lambda r: -r[3])
    res["table"][str(m)] = {"S": n, "distinct": len(set(deltas)),
                            "best_a": best[1], "best_rate": best[0],
                            "top5": rows[:5], "n_units": len(units)}
    print(f"  m = {m:<4}｜S｜ {n:<3}｜單位數 {len(units):<3}"
          f"⟹ 最佳 a = {best[1]}（命中率 {best[0]:.3f}）")
    for a, hit, tot, rate in rows[:5]:
        print(f"      a={a:<3} 命中 {hit}/{tot} = {rate:.3f}")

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
gate("M1 δ 復現（88⟹28、90⟹23、120⟹33）",
     all(t[str(m)]["distinct"] == KNOWN[m] for m in CH),
     str({m: t[str(m)]["distinct"] for m in CH}))
gate("P1 存在 a ∉ {±1} 使協變命中率 ≥ 90%",
     any(t[str(m)]["best_rate"] >= 0.90 for m in CH),
     str({m: round(t[str(m)]["best_rate"], 3) for m in CH}), kind="prediction")
gate("P2 若全 a 命中率 < 50% ⟹ 非協變",
     all(t[str(m)]["best_rate"] < 0.50 for m in CH),
     str({m: round(t[str(m)]["best_rate"], 3) for m in CH}) + "（此閘 PASS ⟹ 非協變成立）",
     kind="prediction")

print("-" * 78)
print("  判讀：P1 否 且 P2 中 ⟹ argmin 非 Galois-協變（純逼近幾何）")
res["gate_fail"] = fail
with open(os.path.join(OUT, "38_galois_covariance.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/38_galois_covariance.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
