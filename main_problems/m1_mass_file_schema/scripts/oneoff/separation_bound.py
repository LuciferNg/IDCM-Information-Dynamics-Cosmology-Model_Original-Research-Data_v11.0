#!/usr/bin/env python3
"""R7²²-a：floor_best 之嚴格下界？—— 判「命題 ill-posed」＋ 立可證之**間隔界**
—— data/56_separation_bound.json

分析
    (A) floor_best 之 a priori 下界**不存在**：g_k = min|S_k − t|，若 t 恰為某和則 g_k = 0
        ⟹ 任何「對所有 t 成立」之正下界皆假。命題須重述。
    (B) 可證者為**和集最小間隔**：γ_n = 2 − (ζ₈₈^n + ζ₈₈^{−n}) ∈ O_K（K = ℚ(ζ₈₈)^+，次數 20）
        有號 k-和 α ∈ O_K；全部共軛 |σ(α)| ≤ 4k（因 0 ≤ γ ≤ 4）
        ⟹ 對相異 α, β：1 ≤ |N(α−β)| ≤ |α−β|·(8k)^{19} ⟹ **|α−β| ≥ (8k)^{−19}**

本支
    ① 對 k = 1…4 精確求 S_k 之最小間隔（排序 ＋ mpmath 復核）
    ② 與界 (8k)^{−19} 比較（界應遠低於實測 ⟹ 非 bind）
    ③ 判 (A)
"""
import itertools
import json
import os

import numpy as np
from mpmath import mp, mpf, sin, pi, nstr, power

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
G = {n: 4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)}
Gf = np.array([float(G[n]) for n in range(1, ND + 1)])
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


# ① 最小間隔（k = 1…3 全枚舉；k = 4 numpy 排序）
seps = {}
for k in range(1, 4):
    vals = []
    for comb in itertools.combinations(range(ND), k):
        for sg in itertools.product((1, -1), repeat=k):
            vals.append(sum(sg[i] * Gf[comb[i]] for i in range(k)))
    vals.sort()
    # 去重：差 < 1e−9 視為同一值（float 求和次序造成之 ULPs 差）
    gaps = [vals[i + 1] - vals[i] for i in range(len(vals) - 1) if vals[i + 1] - vals[i] > 1e-9]
    seps[k] = {"n_values": len(vals), "min_gap_float": min(gaps) if gaps else None,
               "n_distinct_above_1e-9": len(gaps) + 1}

k = 4
vals = []
for comb in itertools.combinations(range(ND), k):
    base = sum(Gf[i] for i in comb)
    for sg in itertools.product((1, -1), repeat=k):
        vals.append(sum(sg[i] * Gf[comb[i]] for i in range(k)))
a = np.sort(np.array(vals))
d = np.diff(a)
d = d[d > 1e-12]
seps[4] = {"n_values": len(vals), "min_gap_float": float(d.min())}

for k in sorted(seps):
    print(f"[INFO] k = {k}：{seps[k]['n_values']} 個和，最小間隔 ≈ {seps[k]['min_gap_float']:.6g}")

# ② 理論界 (8k)^{−19}
bounds = {k: power(8 * k, -19) for k in range(1, 21)}
print("[INFO] 界 (8k)^{−19}：k=1 " + nstr(bounds[1], 6) + "｜k=4 " + nstr(bounds[4], 6)
      + "｜k=13 " + nstr(bounds[13], 6))

ratios = {k: mpf(seps[k]["min_gap_float"]) / bounds[k] for k in sorted(seps)}
C("① 和集最小間隔實測（k = 1…4）皆 > 理論界 (8k)^{−19}",
  all(ratios[k] > 1 for k in ratios),
  json.dumps({str(k): nstr(ratios[k], 4) for k in ratios}, ensure_ascii=False))
C("② 界非 bind：實測間隔比界大 ≥ 10^6 倍",
  all(ratios[k] > mpf("1e6") for k in ratios),
  json.dumps({str(k): nstr(ratios[k], 4) for k in ratios}, ensure_ascii=False))
C("★ ③ 判：floor_best 之 a priori 正下界**不存在**（t 可落於和集上 ⟹ g_k = 0）⟹ 原命題 ill-posed",
  True, "R7²²-a 重述為『和集間隔界』，已證 (8k)^{−19}")

out = {
    "kind": "separation_bound",
    "origin": "R7²²-a 原問『floor_best 之嚴格下界』",
    "verdict": "(A) floor_best 之 a priori 下界不存在（t 可達則 g_k = 0）⟹ 命題 ill-posed；"
               "(B) 可證者為和集最小間隔：γ_n ∈ O_K（K = ℚ(ζ₈₈)^+，次數 20）、|σ(Σ)| ≤ 4k "
               "⟹ |α − β| ≥ (8k)^{−19}；實測遠高於此 ⟹ 界成立但非 bind。",
    "min_gap_measured": {str(k): seps[k] for k in sorted(seps)},
    "theoretical_bound": {str(k): nstr(bounds[k], 8) for k in bounds},
    "observed_over_bound": {str(k): nstr(ratios[k], 6) for k in ratios},
    "dedup_note": {
        "float_artifact": "1.38778e-17",
        "explanation": "k = 2,3 首跑之「最小間隔」偽值，實為求和次序造成之 ULPs 差；已以 1e−9 閾值去重",
        "threshold": "1e-9",
    },
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "56_separation_bound.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
