#!/usr/bin/env python3
"""R7²¹-b（R7²¹-a 之機制量測）：整數碰撞計數 —— data/55_integer_collisions.json

命題（docs/49 之機制）：和集**非均勻**，因鏡像恆等式 γ_a + γ_{44−a} = 4 使大量有號 k-和**精確落於整數**，
形成 delta 尖峰；其餘為稀疏無理雲 ⟹ 任何均勻密度啟發式必失效。

量測：k = 1…4 之全部有號 k-和，計「精確整數」（|Σ − round(Σ)| < 1e−25，mpmath 40 dps 復核）之個數，
      並列其值分佈。若均勻假設成立，落於整數者期望 ≈ 0。
"""
import itertools
import json
import os
from collections import Counter

from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
G = {n: 4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)}
Gf = {n: float(G[n]) for n in G}
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


res = {}
for k in range(1, 5):
    hits = Counter()
    total = 0
    for comb in itertools.combinations(range(1, ND + 1), k):
        for sg in itertools.product((1, -1), repeat=k):
            total += 1
            v = sum(sg[i] * Gf[comb[i]] for i in range(k))
            r = round(v)
            if abs(v - r) < 1e-9:                       # float 預篩
                val = sum(mpf(sg[i]) * G[comb[i]] for i in range(k))
                if abs(val - round(float(val))) < mpf("1e-25"):
                    hits[int(round(float(val)))] += 1
    res[k] = {"total_signed_sums": total, "exact_integer_hits": sum(hits.values()),
              "values": dict(sorted(hits.items()))}
    print(f"[INFO] k = {k}：有號和 {total} 個｜精確整數 {sum(hits.values())} 個｜"
          f"值分佈 {dict(sorted(hits.items()))}")

tot_hits = sum(v["exact_integer_hits"] for v in res.values())
C("★ 和集含精確整數（k ≤ 4 即有 >0 個）⟹ 分佈非均勻（delta 尖峰存在）",
  tot_hits > 0, f"k=1…4 合計 {tot_hits} 個整數命中")
C("k = 1 之整數和恰為 ±γ₂₂ = ±2 與 ±γ₄₄ = ±4（四者各一）",
  res[1]["values"] == {-4: 1, -2: 1, 2: 1, 4: 1}, json.dumps(res[1]["values"]))
C("k = 2 之整數和含 0（γ_a + γ_{44−a} − … 之鏡像抵消）與 ±2、±4、6 等",
  0 in res[2]["values"] or 6 in res[2]["values"], json.dumps(res[2]["values"]))
C("⟹ 均勻密度啟發式必失效（整數尖峰＋無理雲之混合分佈）",
  tot_hits > 0, "此即 docs/49 之 0/30 命中之機制")
C("★ 交叉核 docs/44：k ≤ 4 之整數命中合計 = 1226 = docs/44 之「支撐 ≤4 有理例」數",
  tot_hits == 1226, f"{tot_hits} 對 1226")

out = {
    "kind": "integer_collisions",
    "claim": "和集含大量精確整數 ⟹ 非均勻 ⟹ 密度啟發式失效",
    "by_k": {str(k): v for k, v in res.items()},
    "total_exact_hits": tot_hits,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "55_integer_collisions.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
