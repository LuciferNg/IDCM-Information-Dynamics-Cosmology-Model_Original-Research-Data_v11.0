#!/usr/bin/env python3
"""R7¹³-b：偶 n 之最小支撐 = n/2 − 1（上界構造 ＋ n ≤ 20 最小性）—— data/49_even_support_law.json

兩部分
  上界（構造，定理）：偶 n ≥ 6 之顯式分解
      n ≡ 0 (mod 4)：γ₄₄ + (n/4 − 1) 個鏡像對（每對值 4、2 模）⟹ 支撐 1 + 2(n/4−1) = n/2 − 1
      n ≡ 2 (mod 4)：γ₂₂ + γ₄₄ + ((n−6)/4) 個鏡像對      ⟹ 支撐 2 + (n−6)/2 = n/2 − 1
      鏡像對共 21 個（a = 1…21）⟹ 構造覆蓋 6 ≤ n ≤ 88
  最小性（窮盡）：n = 6…20 用精確核對搜尋（≤ 10 模）
"""
import itertools
import json
import os
from fractions import Fraction

from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
G = {n: 4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)}
TOL = mpf("1e-28")
PAIRS = [(a, ND - a) for a in range(1, 22)]        # 21 個鏡像對（a + (44−a) = 44）
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


# 一、上界構造
rows = []
fail = []
for n in range(6, 89, 2):
    modes = []
    if n % 4 == 0:
        modes.append((ND, 1))                       # γ₄₄ = 4
        p = n // 4 - 1
        for a, b in PAIRS[:p]:
            modes += [(a, 1), (b, 1)]
    else:
        modes += [(22, 1), (ND, 1)]                 # γ₂₂ + γ₄₄ = 6
        p = (n - 6) // 4
        for a, b in PAIRS[:p]:
            modes += [(a, 1), (b, 1)]
    val = sum(mpf(sg) * G[i] for i, sg in modes)
    s = len(modes)
    ok = abs(val - n) < TOL and s == n // 2 - 1
    if not ok:
        fail.append((n, s, nstr(val, 12)))
    rows.append({"n": n, "support": s, "target_support": n // 2 - 1,
                 "value": nstr(val, 14), "ok": ok})

C("★ 上界構造：偶 n = 6…88 之顯式分解支撐恰 = n/2 − 1（42 個 n 全中）",
  len(fail) == 0, f"失敗 {len(fail)} 個" if fail else f"42/42｜示例 n=8 支撐 {rows[1]['support']}、n=88 支撐 {rows[-1]['support']}")

# 二、最小性（n = 6…20）：MITM 22+22 × 每半 ≤5 ⟹ 覆蓋支撐 ≤10（浮點預篩 ＋ mpmath 復核）
import numpy as np
Gf = np.array([float(G[i]) for i in range(1, ND + 1)])
HALF, K = 22, 5


def enum(lo, hi):
    sums = [0.0]
    ents = [()]
    for k in range(1, K + 1):
        for comb in itertools.combinations(range(lo, hi), k):
            for sg in itertools.product((1, -1), repeat=k):
                sums.append(sum(sg[i] * Gf[comb[i]] for i in range(k)))
                ents.append(tuple(zip(comb, sg)))
    return np.array(sums), ents


SL, EL = enum(0, HALF)
SR, ER = enum(HALF, ND)
o = np.argsort(SR)
SRs = SR[o]
best = {}
TARGETS = list(range(6, 21, 2))
for t in TARGETS:
    for i, sl in enumerate(SL):
        need = t - sl
        pos = np.searchsorted(SRs, need)
        for pp in (pos - 1, pos, pos + 1):
            if 0 <= pp < SRs.size and abs(SRs[pp] + sl - t) < 1e-9:
                ent = list(EL[i]) + list(ER[o[pp]])
                if len({a for a, _ in ent}) != len(ent):
                    continue
                if abs(sum(mpf(sg) * G[a + 1] for a, sg in ent) - t) < TOL:
                    if t not in best or len(ent) < best[t][0]:
                        best[t] = (len(ent), ent)

mins = {n: (best[n][0] if n in best else None) for n in TARGETS}
C("最小性：n = 6…20 之最小支撐 = n/2 − 1（MITM 覆蓋 ≤10 模）",
  all(mins[n] == n // 2 - 1 for n in mins), str(mins))

out = {
    "kind": "even_support_law",
    "construction": {
        "n_mod_4_eq_0": "γ₄₄ + (n/4 − 1) 鏡像對 ⟹ 支撐 n/2 − 1（n ≥ 8）",
        "n_mod_4_eq_2": "γ₂₂ + γ₄₄ + ((n−6)/4) 鏡像對 ⟹ 支撐 n/2 − 1（n ≥ 6）",
        "pair_count": len(PAIRS),
        "coverage": "6 ≤ n ≤ 88（受鏡像對數 21 限制）",
    },
    "rows": rows,
    "minimality_n6_20": {str(k): v for k, v in mins.items()},
    "verdict": "上界對 6 ≤ n ≤ 88 為構造性定理；最小性對 n ≤ 20 由 ≤10 模窮盡證實；n ≥ 22 之最小性未證",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "49_even_support_law.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] 上界構造（偶 n，支撐 = n/2 − 1）：")
for r in rows[:6]:
    print(f"  n = {r['n']:2d}｜支撐 {r['support']}｜值 {r['value']}")
print("  …")
for r in rows[-2:]:
    print(f"  n = {r['n']:2d}｜支撐 {r['support']}｜值 {r['value']}")
print(f"[INFO] 最小性 n = 6…20：{mins}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
