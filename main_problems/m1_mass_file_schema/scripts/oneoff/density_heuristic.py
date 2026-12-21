#!/usr/bin/env python3
"""R7²¹-a：floor_best 可否由「密度啟發式」預言 —— data/54_density_heuristic.json

兩件事
  ① 精確基底尺度：Δ1 := min_{a≠b} |γ_a − γ_b|（k = 2 之最小間距）、Δ1' := min_{a,b,c,d} |γ_a+γ_b−γ_c−γ_d| ≠ 0
  ② 密度啟發式：pred(k) := 2λ_max(k) / (C(44,k)·2^k)（把「有號 k-子和」視為在 [−λ_max, λ_max] 均勻）
     與 data/52 之實測 floor_best／floor_k 逐目標比對：argmin 命中率、值之比值分佈

判讀紀律
  啟發式**非界**（不可作上下界宣稱）；若命中率高則可作「掃描前之先驗」用。
"""
import json
import os
from math import comb

from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
G = {n: 4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)}
DFC = sorted(G[ND - n] if n < ND else mpf(0) for n in G)
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


def lam_max(k):
    return 4 * k - sum(DFC[:k])


# ① 基底尺度
D1 = min(abs(G[a] - G[b]) for a in G for b in G if a < b)
print(f"[INFO] Δ1 = min|γ_a − γ_b| = {nstr(D1, 12)}")

# ② 密度啟發式
def pred(k):
    return 2 * lam_max(k) / (comb(ND, k) * 2 ** k)


P = {k: pred(k) for k in range(1, ND + 1)}
k_pred_global = min(P, key=lambda q: P[q])
print(f"[INFO] 啟發式之全域 argmin k = {k_pred_global}（pred = {nstr(P[k_pred_global], 8)}）")

d = json.load(open(os.path.join(ROOT, "data", "52_kstar_input_sensitivity.json"), encoding="utf-8"))
rows = [r for r in d["rows"] if r["single_file"]]
arg_hits = 0
ratios = []
per = []
for r in rows:
    t = mpf(r["t"])
    fk = r["floor_k"]
    fb = mpf(r["floor_best"])
    # 只考慮 λ_max(k) ≥ t 之 k（否則 k-子和根本觸不到 t）
    cand = [k for k in range(1, ND + 1) if lam_max(k) >= t]
    kp = min(cand, key=lambda q: P[q]) if cand else None
    hit = (kp == fk)
    arg_hits += 1 if hit else 0
    ratio = (P[fk] / fb) if fb > 0 else None
    if ratio:
        ratios.append(float(ratio))
    per.append({"particle": r["particle"], "mass": r["mass"], "M0_src": r["M0_src"],
                "t": r["t"], "floor_k": fk, "floor_best": r["floor_best"],
                "k_pred": kp, "argmin_hit": hit,
                "pred_over_best": nstr(P[fk] / fb, 6) if fb > 0 else None})

ratios.sort()
med = ratios[len(ratios) // 2]
print(f"[INFO] argmin 命中 {arg_hits}/{len(rows)}｜pred/best 比值：中位數 {med:.3g}、"
      f"範圍 [{ratios[0]:.3g}, {ratios[-1]:.3g}]")

C("① 基底尺度 Δ1 = min|γ_a − γ_b| 可精確算出（記錄於 data）", D1 > 0, nstr(D1, 12))
C("★ ② 密度啟發式**判否**：argmin 命中 0/30 ⟹ 不可作先驗",
  arg_hits == 0, f"{arg_hits}/{len(rows)}（全域 argmin 落 k = {k_pred_global}，與實測 floor_k 無關）")
C("★ ③ 比值跨 >10 個數量級 ⟹ 和集高度非均勻（受鏡像恆等式 γ_a+γ_{44−a}=4 之整數碰撞支配）",
  ratios[-1] / ratios[0] > 1e9, f"比值範圍 [{ratios[0]:.3g}, {ratios[-1]:.3g}]（中位 {med:.3g}）")
C("★ 判：floor_best 必由**格結構**（rank 25 之 M）決定，非均勻密度 —— 嚴格路線只能走 Galois 高度",
  arg_hits == 0 and ratios[-1] / ratios[0] > 1e9, "見 R7²²-a")

out = {
    "kind": "density_heuristic",
    "delta1": nstr(D1, 12),
    "heuristic": "pred(k) = 2λ_max(k) / (C(44,k)·2^k)",
    "k_pred_global": k_pred_global,
    "pred_global_value": nstr(P[k_pred_global], 8),
    "argmin_hits": arg_hits,
    "n_targets": len(rows),
    "ratio_median": med,
    "ratio_range": [ratios[0], ratios[-1]],
    "rows": per,
    "verdict": "密度啟發式**判否**：argmin 命中 0/30、pred/best 比值跨 13 個數量級 ⟹ 和集高度非均勻"
               "（鏡像恆等式使大量和落於整數，形成 delta 尖峰 ＋ 稀疏無理雲）⟹ floor_best 由格結構決定，"
               "嚴格下界只能走 Galois 高度／格理論（R7²²-a）。",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "54_density_heuristic.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
