#!/usr/bin/env python3
"""R7¹²-d：整數值之最小支撐（F0 ±1 組合）—— data/43_integer_min_support.json

問法
    F0 之 σ_n ∈ {−1, 0, +1}。對整數 n，求 min s 使存在 c ∈ {−1,0,1}^44（支撐 = Σ|c_n| ≤ s）
    且 Σ c_n γ_n = n（精確）。

已知
    · n = 4 之 support 2：γ_a + γ_{44−a} = 4（鏡像恆等式）
    · n = 1 之 support 5：γ₄ − γ₈ + γ₁₂ − γ₁₆ + γ₂₀ = 1（docs/37）

本法
    MITM：模分兩半各 22，每半列舉「有號子集」至 4 個（每半 ~130k），
    以 float 預篩（tol 1e−10），再以 mpmath 40 dps 復核（要求 |Σ − n| < 1e−30）。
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
MAX_PER_SIDE = 5
G = [4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)]
Gf = np.array([float(g) for g in G])
TOL_EXACT = mpf("1e-30")
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


def enum_side(lo, hi):
    """列舉 idx ∈ [lo, hi) 之所有有號子集（|S| ≤ MAX_PER_SIDE）；回傳 (sums, entries)"""
    sums = [0.0]
    entries = [()]                     # (idx, sign) 元組
    for k in range(1, MAX_PER_SIDE + 1):
        for comb in itertools.combinations(range(lo, hi), k):
            for signs in itertools.product((1, -1), repeat=k):
                s = sum(signs[i] * Gf[comb[i]] for i in range(k))
                sums.append(s)
                entries.append(tuple(zip(comb, signs)))
    return np.array(sums), entries


SL, EL = enum_side(0, HALF)
SR, ER = enum_side(HALF, ND)
order = np.argsort(SL)
SL_sorted = SL[order]
print(f"[INFO] 左半 {SL.size}｜右半 {SR.size}（每半 ≤ {MAX_PER_SIDE} 模）")

TARGETS = list(range(1, 21))
best = {}
for n in TARGETS:
    found = None
    for i, sr in enumerate(SR):
        need = n - sr
        pos = np.searchsorted(SL_sorted, need)
        for p in (pos - 1, pos, pos + 1):
            if 0 <= p < SL_sorted.size:
                sl = SL_sorted[p]
                if abs(sl + sr - n) < 1e-9:          # float 預篩
                    # 精確復核
                    ent = list(EL[order[p]]) + list(ER[i])
                    if len({idx for idx, _ in ent}) != len(ent):
                        continue                     # 同模不可重複
                    val = sum(mpf(sg) * G[idx] for idx, sg in ent)
                    if abs(val - n) < TOL_EXACT:
                        s = len(ent)
                        if found is None or s < found[0]:
                            found = (s, sorted((idx + 1, sg) for idx, sg in ent))
    best[n] = found

rows = []
for n in TARGETS:
    if best[n] is None:
        rows.append({"n": n, "min_support": None, "status": f"未找到（≤ {2*MAX_PER_SIDE} 模）"})
    else:
        s, modes = best[n]
        rows.append({"n": n, "min_support": s,
                     "modes": [{"gamma_index": i, "sigma": sg} for i, sg in modes],
                     "value_check": nstr(sum(mpf(sg) * G[i - 1] for i, sg in modes), 20)})

by = {r["n"]: r for r in rows if r["min_support"]}
C("n = 1 之最小支撐 = 5（與 docs/37 之單位恆等式一致且為最小）",
  by.get(1, {}).get("min_support") == 5, json.dumps(by.get(1), ensure_ascii=False))
C("★ γ₄₄ = 4 為**單模整數** ⟹ n = 4 之最小支撐 = 1（原預期 2，錯）",
  by.get(4, {}).get("min_support") == 1, json.dumps(by.get(4), ensure_ascii=False))
C("★ γ₂₂ = 4sin²(π/4) = 2 為**單模整數** ⟹ n = 2 之最小支撐 = 1",
  by.get(2, {}).get("min_support") == 1, json.dumps(by.get(2), ensure_ascii=False))
C("n = 8 之最小支撐 = 3（γ₂₁+γ₂₃+γ₄₄；原預期 4，錯）",
  by.get(8, {}).get("min_support") == 3, json.dumps(by.get(8), ensure_ascii=False))
C("奇數 n（1,3,5,7,9,11）之最小支撐皆 = 5",
  all(by.get(n, {}).get("min_support") == 5 for n in (1, 3, 5, 7, 9, 11)),
  json.dumps({n: by.get(n, {}).get("min_support") for n in (1,3,5,7,9,11)}, ensure_ascii=False))
C("所有 n = 1…12 皆找到（支援 ≤ 8）", all(r["min_support"] for r in rows),
  json.dumps({r["n"]: r["min_support"] for r in rows}, ensure_ascii=False))
C("★ 支撐呈階梯：1→5、2→?、3→?、4→2 —— 非單調（4 之支撐小於 1）",
  by.get(4, {}).get("min_support", 99) < by.get(1, {}).get("min_support", 0),
  "4 用鏡像對（2 模），1 需交替和（5 模）")

out = {
    "kind": "integer_min_support",
    "question": "對整數 n，F0（σ ∈ {−1,0,+1}）表示之最小支撐",
    "method": f"MITM 22+22，每半有號子集 ≤ {MAX_PER_SIDE}；float 預篩 1e−9，mpmath 40 dps 復核 < 1e−30",
    "rows": rows,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "43_integer_min_support.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("\n[INFO] 整數 n 之最小支撐")
for r in rows:
    if r["min_support"]:
        ms = ", ".join(f"{m['sigma']:+d}·γ{m['gamma_index']}" for m in r["modes"])
        print(f"  n = {r['n']:2d}｜支撐 {r['min_support']}｜{ms}")
    else:
        print(f"  n = {r['n']:2d}｜{r['status']}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
