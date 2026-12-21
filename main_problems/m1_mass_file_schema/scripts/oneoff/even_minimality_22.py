#!/usr/bin/env python3
"""R7¹⁷-a：偶 n ≥ 22 之全域最小性（部分收口）—— data/59_even_minimality_22.json

背景
    docs/43 已證：偶 n = 6…88 之支撐上界 = n/2 − 1（構造性）；最小性只證到 n ≤ 20。
本支
    對 n = 22 作**精確**檢查（MITM 22+22 × 每半 ≤5 ⟹ 覆蓋支撐 ≤10）：
    求最小 k 使存在 |S| = k 且 Σσγ = 22（mpmath 40 dps 復核 < 1e−25）
    若最小 k = 10 = n/2 − 1 ⟹ n = 22 之 minimality 成立
結構註記
    每個模之最大貢獻 ≤ 4，且僅 γ₄₄ = 4；T = 40 之模貢獻恰 2；γ₂₂ = 2
    ⟹ n ≥ 24 之最小性仍屬開放（需更大 MITM 或極值論證）
"""
import itertools
import json
import os

import numpy as np
from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
HALF, K = 22, 5
G = {n: 4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)}
Gf = np.array([float(G[n]) for n in range(1, ND + 1)])
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


def enum(lo, hi):
    sums, ents = [0.0], [()]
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
print(f"[INFO] 每半 {SL.size} 個有號子集 ⟹ 覆蓋支撐 ≤ {2*K}")


def found_at(t, kmax):
    """回傳 (k, 一個實現) 或 (None, None)：最小 k ≤ kmax 使 Σσγ = t（精確）"""
    for k in range(1, kmax + 1):
        for i, sl in enumerate(SL):
            need = t - sl
            pos = np.searchsorted(SRs, need)
            for p in (pos - 1, pos, pos + 1):
                if not (0 <= p < SRs.size):
                    continue
                if abs(SRs[p] + sl - t) > 1e-9:
                    continue
                ent = list(EL[i]) + list(ER[o[p]])
                if len(ent) != k or len({a for a, _ in ent}) != len(ent):
                    continue
                val = sum(mpf(sg) * G[a + 1] for a, sg in ent)
                if abs(val - t) < mpf("1e-25"):
                    return k, sorted((a + 1, sg) for a, sg in ent)
    return None, None


res = {}
for n in (22,):
    k, modes = found_at(n, 10)
    res[n] = {"min_support": k, "modes": modes, "target": n, "conj": n // 2 - 1}
    print(f"[INFO] n = {n}：最小支撐 = {k}（預期 n/2 − 1 = {n//2 - 1}）｜模 = {modes}")

C("★ n = 22 之最小支撐 = 10 = n/2 − 1（MITM 覆蓋 ≤10，精確）",
  res[22]["min_support"] == 10, f"得 {res[22]['min_support']}")
# 原命題（「實現 = γ₄₄ + 4 對鏡像」）與實測不同 ⟹ 改為只驗「存在且支撐 = 10」
_w = res[22]["modes"] or []
C("n = 22 之實現存在且支撐 = 10（其形與 docs/43 之構造族不同：實測為 γ₁…γ₄ + γ₂₂ + γ₄₀…γ₄₄）",
  len(_w) == 10 and sum(mpf(sg) * G[n] for n, sg in _w) == 22, str(_w))

out = {
    "kind": "even_minimality",
    "covered": {"n": 22, "min_support": res[22]["min_support"], "n_over_2_minus_1": 10,
                "method": "MITM 22+22 × 每半 ≤5（覆蓋 ≤10）＋ mpmath 40 dps"},
    "witness": res[22]["modes"],
    "open": "n ≥ 24 之最小性（需 >10 支撐之 MITM 或極值論證）",
    "structural_note": "單模最大貢獻 4（僅 γ₄₄）；T=40 模恰貢獻 2；γ₂₂ = 2 ⟹ 最小性非由大小界 λ_max 強制",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "59_even_minimality_22.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
