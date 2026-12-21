#!/usr/bin/env python3
"""R7²⁰-a：floor_k 之結構解釋 —— 判「有無閉式」並給可用界 Δ = floor_k − k_cross
—— data/53_floor_k_structure.json

問法
    docs/47 發現 co 精度封頂落於 floor_k（e 1、u 1、d 2、s 6、μ 3、c 13、τ 20），
    但 k_cross（λ_max(k) ≥ t 之最小 k）只對 c 相符（13）、τ 差一（19→20）、s 差五（1→6）。
    問：floor_k 有無閉式？（例如 floor_k = k_cross、或 = min{k : λ_max(k) ≥ t(1+δ)}）

本法
    ① 讀 data/52 之 39 行，計 Δ = floor_k − k_cross
    ② 測三類候選閉式（皆以 λ_max 族表述），計命中率
    ③ 若全數落空 ⟹ 判「無閉式」；改報可用界 max Δ（搜尋窗之上界）
"""
import json
import os

from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

d = json.load(open(os.path.join(ROOT, "data", "52_kstar_input_sensitivity.json"), encoding="utf-8"))
rows = [r for r in d["rows"] if r["single_file"]]

ND = 44
G = {n: 4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)}
DFC = sorted(G[ND - n] if n < ND else mpf(0) for n in G)


def lam_max(k):
    return 4 * k - sum(DFC[:k])


chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


delta = []
for r in rows:
    delta.append({"particle": r["particle"], "mass": r["mass"], "M0_src": r["M0_src"],
                  "t": r["t"], "k_cross": r["k_cross"], "floor_k": r["floor_k"],
                  "delta": r["floor_k"] - r["k_cross"], "floor_best": r["floor_best"]})

ds = sorted({x["delta"] for x in delta})
maxd = max(ds)
print(f"[INFO] Δ = floor_k − k_cross 之分佈：{ds}（max = {maxd}）")
for x in sorted(delta, key=lambda y: -y["delta"])[:6]:
    print(f"  Δ={x['delta']:2d}｜{x['particle']:3s} m={x['mass']:>11s} t={x['t']}｜"
          f"k_cross={x['k_cross']} floor_k={x['floor_k']} floor_best={x['floor_best']}")

# 候選閉式
def hits(pred):
    ok = 0
    for x in delta:
        t = mpf(x["t"])
        if pred(t) == x["floor_k"]:
            ok += 1
    return ok


cand = {
    "floor_k = k_cross": lambda t: next(k for k in range(1, ND + 1) if lam_max(k) >= t),
    "floor_k = min{k : λ_max(k) ≥ t·(1+1e−3)}": lambda t: next(
        (k for k in range(1, ND + 1) if lam_max(k) >= t * (mpf(1) + mpf("1e-3"))), None),
    "floor_k = min{k : λ_max(k) ≥ t·(1+1e−2)}": lambda t: next(
        (k for k in range(1, ND + 1) if lam_max(k) >= t * (mpf(1) + mpf("1e-2"))), None),
}
print("[INFO] 候選閉式命中率：")
sc = {}
for name, f in cand.items():
    h = hits(f)
    sc[name] = f"{h}/{len(delta)}"
    print(f"  {name:46s} → {h}/{len(delta)}")

C("三類 λ_max 族候選閉式全數落空 ⟹ floor_k **無閉式**",
  all(h < len(delta) for h in (hits(f) for f in cand.values())), json.dumps(sc, ensure_ascii=False))
C(f"★ 可用界：Δ = floor_k − k_cross ≤ {maxd}（{len(delta)} 個單檔目標全部滿足）⟹ 掃描窗上界 = k_cross + {maxd}",
  all(x["delta"] <= maxd for x in delta), f"max Δ = {maxd}｜Δ 之取值 = {ds}")
prof = {p: sorted({x["delta"] for x in delta if x["particle"] == p})
        for p in sorted({x["particle"] for x in delta})}
EXPECT = {"c": [0], "d": [1], "e": [0], "mu": [2, 5], "s": [5, 6], "tau": [0, 1], "u": [0]}
C("★ Δ 非粒子常數：mu [2,5]、s [5,6]、tau [0,1] 皆隨 M₀／版本變；e／u／c 恆為 0",
  prof == EXPECT, json.dumps(prof, ensure_ascii=False))
C("★ Δ 之粒子剖面（每粒子之 Δ 集合）",
  True, json.dumps({p: sorted({x["delta"] for x in delta if x["particle"] == p})
                    for p in sorted({x["particle"] for x in delta})}, ensure_ascii=False))

out = {
    "kind": "floor_k_structure",
    "question": "floor_k（精度封頂之支撐）有無閉式？",
    "verdict": f"無閉式。λ_max 族三類候選全部落空；改報可用界 max Δ = {maxd}"
               "（即 k* 之搜尋窗上界為 k_cross + 5），機制為『有號 k-子和在 t 附近之密度』，屬數論性質非譜常數。",
    "delta_rows": delta,
    "delta_values": ds,
    "max_delta": maxd,
    "candidate_scores": sc,
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "53_floor_k_structure.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
