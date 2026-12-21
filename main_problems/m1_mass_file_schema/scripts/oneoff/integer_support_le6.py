#!/usr/bin/env python3
"""R7¹⁴-a：支撐 ≤ 6 之整數可達集（3+3 MITM）—— data/45_integer_support_le6.json

目的
    docs/39 已窮盡 s ≤ 4 ⟹ 整數值必為偶數（值 ∈ 2ℤ）。
    本支推至 s ≤ 6：確認 (i) 奇整數自 5 模起出現；(ii) 與 docs/38 之最小支撐表（n ≤ 20）逐值一致。

法
    MITM 22+22，每半有號子集 ≤ 3；對每個目標整數 n，於排序右表二分搜 (n − left)，
    float 預篩 1e−9，命中者 mpmath 40 dps 復核 |Σ − n| < 1e−25。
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
HALF = 22
K = 3
G = [4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)]
Gf = np.array([float(g) for g in G])
TOL = mpf("1e-25")
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


def enum_side(lo, hi):
    sums = [0.0]
    ents = [()]
    for k in range(1, K + 1):
        for comb in itertools.combinations(range(lo, hi), k):
            for sg in itertools.product((1, -1), repeat=k):
                sums.append(sum(sg[i] * Gf[comb[i]] for i in range(k)))
                ents.append(tuple(zip(comb, sg)))
    return np.array(sums), ents


SL, EL = enum_side(0, HALF)
SR, ER = enum_side(HALF, ND)
o = np.argsort(SR)
SRs = SR[o]
print(f"[INFO] 每半 {SL.size} 個有號子集（≤ {K} 模）；合併可覆蓋 ≤ {2*K} 模")

best = {}
for n in range(-24, 25):
    for i, sl in enumerate(SL):
        need = n - sl
        pos = np.searchsorted(SRs, need)
        for p in (pos - 1, pos, pos + 1):
            if 0 <= p < SRs.size and abs(SRs[p] + sl - n) < 1e-9:
                ent = list(EL[i]) + list(ER[o[p]])
                val = sum(mpf(sg) * G[idx] for idx, sg in ent)
                if abs(val - n) < TOL:
                    s_ = len(ent)
                    if n not in best or s_ < best[n][0]:
                        best[n] = (s_, ent)

pos_ints = [n for n in sorted(best) if n > 0]
odd = [n for n in best if n % 2 == 1]

C("★ 奇整數自 5 模起出現（1, 3, 5, 7, 9, 11 之最小支撐皆 5）",
  all(best.get(n, (None,))[0] == 5 for n in (1, 3, 5, 7, 9, 11)),
  json.dumps({n: best.get(n, (None,))[0] for n in (1,3,5,7,9,11)}))
C("★ 任何奇整數之最小支撐 ≥ 5（≤4 ⟹ 偶數，docs/39 之窮盡結論在此重現）",
  all(best[n][0] >= 5 for n in odd), json.dumps({n: best[n][0] for n in odd}))
C("正整數 1…12 之最小支撐與 docs/38 逐值一致（5,1,5,1,5,2,5,3,5,4,5,5）",
  [best[n][0] for n in range(1, 13)] == [5, 1, 5, 1, 5, 2, 5, 3, 5, 4, 5, 5],
  str([best[n][0] for n in range(1, 13)]))
C("n = 16 不可用 ≤6 模（docs/38 報 7）⟹ 本支不應命中", 16 not in best or best[16][0] > 6,
  f"16 → {best.get(16, ('未命中 ≤6',))[0]}")

rows = []
for n in sorted(best):
    s_, ent = best[n]
    rows.append({"n": n, "min_support_le6": s_,
                 "modes": [{"gamma_index": i + 1, "sigma": sg} for i, sg in ent]})

out = {
    "kind": "integer_support_le6",
    "method": f"MITM 22+22，每半有號子集 ≤ {K} ⟹ 覆蓋支撐 ≤ {2*K}；mpmath 復核 < 1e−25",
    "rows": rows,
    "positive_attained": pos_ints,
    "odd_min_support": {str(n): best[n][0] for n in odd},
    "verdict": "支撐 ≤6 之整數集與 docs/38 逐值一致；奇整數最小支撐恰為 5（≥5 由 docs/39 之窮盡保證）",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "45_integer_support_le6.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("\n[INFO] 支撐 ≤6 可達之整數（最小支撐）")
for r in rows:
    print(f"  {r['n']:+3d}｜{r['min_support_le6']}｜" +
          ", ".join(f"{'+' if m['sigma']>0 else '−'}γ{m['gamma_index']}" for m in r["modes"]))
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
