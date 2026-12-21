#!/usr/bin/env python3
"""R7¹³-a：奇整數之 5 模下限（窮盡證明）—— data/44_odd_integer_lower_bound.json

宣稱（有限域 ⟹ 可窮盡證明）
    以 s ≤ 4 個模（σ ∈ {−1,0,+1}，模不重複）之和，**不可能**等於任何奇整數。
    域之所以有限：|Σ| ≤ 4·γ₄₄ = 16 ⟹ 可能的奇整數僅 ±1, ±3, …, ±15。

順帶
    列出 s ≤ 4 可達之整數集合 ⟹ 得 R7¹³-b 之部分下界（12 需 ≥ 5 模）。
"""
import json
import os
import itertools

import numpy as np
from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
G = [4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)]
Gf = np.array([float(g) for g in G])
TOL = mpf("1e-25")
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


hits = {}          # integer -> (support, modes)
counts = {}
for s in range(1, 5):
    cnt = 0
    cand = []
    for comb in itertools.combinations(range(ND), s):
        base = sum(Gf[i] for i in comb)
        for signs in itertools.product((1, -1), repeat=s):
            v = sum(signs[k] * Gf[comb[k]] for k in range(s))
            cnt += 1
            # 預篩：距最近整數 < 1e−6
            r = round(v)
            if abs(v - r) < 1e-6:
                cand.append((v, comb, signs))
    counts[s] = cnt
    for v, comb, signs in cand:
        mode = tuple(sorted(((i + 1, sg) for i, sg in zip(comb, signs))))
        val = sum(mpf(sg) * G[i - 1] for i, sg in mode)   # mode 存 1-based 索引
        r = round(float(val))
        if abs(val - r) < TOL:
            r = int(r)
            if r not in hits or s < hits[r][0]:
                hits[r] = (s, mode)
    print(f"[INFO] s = {s}：列舉 {cnt} 個有號組合；累計整數命中 {len(hits)} 個")

ints = sorted(hits)
odd_attained = [i for i in ints if i % 2 == 1]
C("★ 窮盡：s ≤ 4 之任何 ±γ 組合皆不等於奇整數（含 ±1…±15 之全部奇數域）",
  len(odd_attained) == 0, f"可達整數 = {ints}")
C("s ≤ 4 可達之正整數 = {2, 4, 6, 8, 10}（12 不在內）",
  [i for i in ints if i > 0] == [2, 4, 6, 8, 10], f"正 = {[i for i in ints if i > 0]}")
C("⟹ 奇整數之最小支撐 ≥ 5（1 不在 s ≤ 4 之可達集，結合 docs/38 之 1 → 5 得 = 5）",
  len(odd_attained) == 0 and 1 not in hits, f"1 ∈ 可達集？{1 in hits}")
C("⟹ 12 之最小支撐 ≥ 5（docs/38 報 5 ⟹ 合成 = 5，tight）",
  12 not in hits or hits[12][0] >= 5, f"12 → 支撐 {hits.get(12, ('未在 ≤4',))[0]}")

out = {
    "kind": "odd_integer_lower_bound",
    "claim": "s ≤ 4 個 ±γ 之和 ≠ 任何奇整數（窮盡；域有限因 |Σ| ≤ 16）",
    "enumerated": counts,
    "integers_attained_with_s_le_4": {str(i): {"support": hits[i][0],
                                               "modes": [{"gamma_index": a, "sigma": sg} for a, sg in hits[i][1]]}
                                      for i in ints},
    "odd_attained": odd_attained,
    "verdict": "奇整數需 ≥ 5 模（有限域窮盡，非取樣）；1 之支撐 = 5 ⟹ 下限 tight",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "44_odd_integer_lower_bound.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("\n[INFO] s ≤ 4 可達之整數（支撐, 模）")
for i in ints:
    s_, mode = hits[i]
    print(f"  {i:+3d}｜支撐 {s_}｜" + ", ".join(f"{'+' if sg>0 else '−'}γ{a}" for a, sg in mode))
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
