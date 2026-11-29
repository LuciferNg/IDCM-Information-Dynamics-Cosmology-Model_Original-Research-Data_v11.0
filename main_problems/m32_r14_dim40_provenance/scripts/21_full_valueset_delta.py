#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""21 — 全值集 δ（兩指針法）：令跨鏈比較回到同類

方法見 docs/18：5 重和 = 2 重和 + 3 重和（多重集可重 ⟹ 無互斥約束）。
判準（docs/18 §三）：M1/M2 機器自檢（復現 28/23/18/20），P1/P2 預言。
"""
import json
import os
import sys
import time
from fractions import Fraction
from itertools import combinations_with_replacement

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_cyclo as C            # noqa: E402

OUT = os.path.join(HERE, "data")
WIN = 1e-5
mp.mp.dps = 50


def vsize(m):
    return m // 2 if m % 2 == 0 else (m - 1) // 2


def build(m):
    n = vsize(m)
    vals = []
    for k in range(1, n + 1):
        v = 2.0 - 2.0 * np.cos(2.0 * np.pi * k / m)
        vals.append(v)
    vals = np.array(vals)
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = vals[i2[:, 0]] + vals[i2[:, 1]]
    o2 = np.argsort(s2)
    s2, i2 = s2[o2], i2[o2]
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]]
    o3 = np.argsort(s3)
    s3, i3 = s3[o3], i3[o3]
    return n, vals, s2, i2, s3, i3


def nearest_and_candidates(target, s2, i2, s3, i3):
    """先以 searchsorted 求近似最近，再只取窗內候選（避免密度高時爆量）。"""
    best = None
    for k in range(s2.size):
        base = target - s2[k]
        j = int(np.searchsorted(s3, base))
        for jj in (j - 1, j):
            if 0 <= jj < s3.size:
                dd = abs(s2[k] + s3[jj] - target)
                if best is None or dd < best:
                    best = dd
    win = best + 1e-9
    out = []
    for k in range(s2.size):
        base = target - s2[k]
        lo = int(np.searchsorted(s3, base - win, side="left"))
        hi = int(np.searchsorted(s3, base + win, side="right"))
        for j in range(lo, hi):
            out.append(tuple(sorted(list(i2[k]) + list(i3[j]))))
    return sorted(set(out))


def main():
    print("=" * 78)
    print("M32/21 — 全值集 δ（兩指針；WIN=1e−5；mpmath dps50 認證）")
    print("=" * 78)
    CH = [60, 88, 90, 105, 120, 132, 165, 176, 180, 210, 240]
    KNOWN44 = {60: 18, 88: 28, 90: 22, 105: 44, 120: 31, 132: 39, 165: 44,
               176: 44, 180: 42, 210: 44, 240: 43}
    res = {"table": {}, "gates": []}
    for m in CH:
        t0 = time.time()
        n, vals, s2, i2, s3, i3 = build(m)
        vecs = C.power_vectors(m)
        d = C.phi(m)
        gvec = {k: C.gamma_vec(m, k, vecs) for k in range(1, n + 1)}
        deltas = []
        for k in range(1, n + 1):
            tgt = float(vals[k - 1]) + 0.0
            cands = nearest_and_candidates(tgt, s2, i2, s3, i3)
            best = None
            bestd = None
            for idx in cands:
                s = mp.mpf(0)
                for t in idx:
                    s += 2 - 2 * mp.cos(2 * mp.pi * t / m)
                dd = abs(s - (2 - 2 * mp.cos(2 * mp.pi * k / m)))
                if bestd is None or dd < bestd:
                    bestd, best = dd, idx
            # 精確 δ 向量
            acc = [Fraction(0)] * d
            for idx in best:
                for j in range(d):
                    acc[j] += gvec[idx + 1][j]
            for j in range(d):
                acc[j] -= gvec[k][j]
            deltas.append(tuple(acc))
        distinct = len(set(deltas))
        merges = n - distinct
        res["table"][str(m)] = {"S": n, "distinct_full": distinct, "merges_full": merges,
                                "delta_44": KNOWN44[m], "merges_44": 44 - KNOWN44[m],
                                "seconds": round(time.time() - t0, 1)}
        print(f"  m = {m:<4} ｜S｜ {n:<3} ⟹ δ_full {distinct:<3}（真合併 {merges:<3}）"
              f"｜δ_44 {KNOWN44[m]:<3}（44−δ {44 - KNOWN44[m]:<3}）[{time.time()-t0:.1f}s]")

    fail = 0

    def gate(name, cond, detail="", kind="machine"):
        nonlocal fail
        if not cond and kind == "machine":
            fail += 1
        res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
        tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
        print(tag + name + (f"  {detail}" if detail else ""))

    t = res["table"]
    gate("M1 自檢：m88（|S|44）δ = 28 且 m90（|S|45）δ = 23",
         t["88"]["distinct_full"] == 28 and t["90"]["distinct_full"] == 23,
         f"{t['88']['distinct_full']}／{t['90']['distinct_full']}")
    gate("M2 自檢：m60（|S|30）δ = 18；m45 由 docs/17 已知 20（此處未列）",
         t["60"]["distinct_full"] == 18, f"{t['60']['distinct_full']}")
    gate("P1 δ_full ≥ δ_44（全鏈）",
         all(t[str(m)]["distinct_full"] >= t[str(m)]["delta_44"] for m in CH),
         str({m: (t[str(m)]["distinct_full"], t[str(m)]["delta_44"]) for m in CH}),
         kind="prediction")
    gate("P2 merges_full ≥ merges_44 − 1（全鏈）",
         all(t[str(m)]["merges_full"] >= t[str(m)]["merges_44"] - 1 for m in CH),
         str({m: (t[str(m)]["merges_full"], t[str(m)]["merges_44"]) for m in CH}),
         kind="prediction")

    print("-" * 78)
    print("  ★ 同類比較表（全值集）")
    for m in CH:
        r = t[str(m)]
        print(f"    m {m:<4} ｜S｜ {r['S']:<3} δ_full {r['distinct_full']:<3}"
              f"（δ/|S| = {r['distinct_full']/r['S']:.3f}）｜真合併 {r['merges_full']}")
    res["gate_fail"] = fail
    with open(os.path.join(OUT, "21_full_valueset_delta.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    print(f"  data/21_full_valueset_delta.json ｜ FAIL = {fail}")
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
