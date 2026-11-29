#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""23 — MX11：偶 m 合併之通道歸屬（C2 伴侶通道 vs 高支撐通道）

判準（docs/21，寫於計算之前）：
  M1 全值集 δ 復現 scripts/21–22（88⟹28、180⟹56、240⟹75）
  M2 合併對總數 ≥ |S| − δ
  P1 C2 通道覆蓋 ≥ 70% 之合併對（各偶鏈）
  P2 C2 對率（C2對/|S|）∈ [0.25, 0.40]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
CH = [60, 88, 90, 96, 108, 120, 128, 132, 156, 176, 180, 192, 210, 224, 240]
KNOWN = {60: 18, 88: 28, 90: 23, 96: 32, 108: 36, 120: 33, 128: 41, 132: 42,
         156: 49, 176: 57, 180: 56, 192: 62, 210: 65, 224: 75, 240: 75}

print("=" * 78)
print("M32/23 — 偶 m 合併之通道歸屬（C2 vs 高支撐）")
print("=" * 78)
res = {"table": {}, "gates": []}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    distinct = len(set(deltas))
    groups = {}
    for k, dv in enumerate(deltas, start=1):
        groups.setdefault(dv, []).append(k)
    half = m // 2
    tot = c2 = high = 0
    for ns in groups.values():
        if len(ns) < 2:
            continue
        for i in range(len(ns)):
            for j in range(i + 1, len(ns)):
                a, b = ns[i], ns[j]
                tot += 1
                Ea = {t + 1 for t in argmins[a - 1]}
                Eb = {t + 1 for t in argmins[b - 1]}
                sa, sb = half - a, half - b
                ok = (1 <= sb <= n and 1 <= sa <= n and sb in Ea and sa in Eb)
                if ok:
                    c2 += 1
                else:
                    high += 1
    res["table"][str(m)] = {"S": n, "distinct": distinct, "merges": n - distinct,
                            "pairs": tot, "c2": c2, "high": high,
                            "c2_rate_over_S": c2 / n, "high_rate_over_S": high / n,
                            "c2_share": c2 / tot if tot else 0.0, "seconds": sec}
    print(f"  m = {m:<4} ｜S｜ {n:<3} δ {distinct:<3}（合併 {n-distinct:<3}）｜"
          f"合併對 {tot:<3} = C2 {c2:<3} + 高 {high:<3}｜C2/|S| {c2/n:<6.3f}｜"
          f"C2 佔 {100*c2/tot if tot else 0:.0f}% [{sec}s]")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


t = res["table"]
gate("M1 復現 δ（88⟹28、180⟹56、240⟹75、90⟹23）",
     all(t[str(m)]["distinct"] == KNOWN[m] for m in CH),
     str({m: (t[str(m)]["distinct"], KNOWN[m]) for m in (88, 180, 240, 90)}))
gate("M2 合併對總數 ≥ |S| − δ",
     all(t[str(m)]["pairs"] >= t[str(m)]["merges"] for m in CH), "")
gate("P1 C2 通道覆蓋 ≥ 70% 之合併對（各偶鏈）",
     all(t[str(m)]["c2_share"] >= 0.70 for m in CH),
     str({m: round(t[str(m)]["c2_share"], 2) for m in CH}), kind="prediction")
gate("P2 C2 對率（C2/|S|）∈ [0.25, 0.40]",
     all(0.25 <= t[str(m)]["c2_rate_over_S"] <= 0.40 for m in CH),
     str({m: round(t[str(m)]["c2_rate_over_S"], 3) for m in CH}), kind="prediction")

print("-" * 78)
print("  ★ 通道表")
for m in CH:
    r = t[str(m)]
    print(f"    m {m:<4} ｜S｜ {r['S']:<3} 合併率 {r['merges']/r['S']:.3f}"
          f" ｜C2率 {r['c2_rate_over_S']:.3f} ｜高支撐率 {r['high_rate_over_S']:.3f}")
res["gate_fail"] = fail
with open(os.path.join(OUT, "23_channel_attribution.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/23_channel_attribution.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
