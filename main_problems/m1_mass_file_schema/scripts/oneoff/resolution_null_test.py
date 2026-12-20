#!/usr/bin/env python3
"""R7⁗-b：`s` 之分辨極限（6.42e−07）係結構下界抑或計數巧合？—— 生產 data/31_resolution_null_test.json

問題
    docs/24 報 s 之 best(k) 於 k = 6 觸底 6.42e−07，且 k ≥ 7 亦無更小 ⟹ 全 44 模下 s 之
    最佳相對誤差 ~6e−07。此係「結構限制」抑或「子集和之計數巧合」？

判法（null test，零假設 = 巧合）
    若 k 子集和在 t 附近之分布「無結構」，則 N_k = C(44,k) 個樣本之最近距離期望為
        δ_exp(k) ≈ 1 / (2 N_k f_k(t))          （f_k = k 子集和之密度）
    f_k(t) 由蒙地卡羅（隨機 k 子集）在窗 w = 0.01 t 內之密度估算。
    判：obs(k) ≈ δ_exp(k)（同數量級）⟹ 巧合；obs(k) ≪ δ_exp(k) ⟹ 結構。
"""
import json
import os
import math
import random
import numpy as np
from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
M0 = mpf("27.9009145112")
G = [4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)]
Gf = np.array([float(g) for g in G])
half = ND // 2


def enum(arr):
    sums = np.zeros(1)
    cnts = np.zeros(1, dtype=np.int16)
    for v in arr:
        sums = np.concatenate([sums, sums + v])
        cnts = np.concatenate([cnts, cnts + 1])
    return sums, cnts


SA, CA = enum(Gf[:half])
SB, CB = enum(Gf[half:])
SBk = {j: np.sort(SB[CB == j]) for j in range(0, len(Gf[half:]) + 1) if (CB == j).any()}


def best_for_k(t, k):
    tf = float(t)
    best = 1e9
    for s_ in range(0, k + 1):
        j = k - s_
        if j not in SBk:
            continue
        grp = SBk[j]
        sa = SA[CA == s_]
        if sa.size == 0:
            continue
        need = tf - sa
        pos = np.searchsorted(grp, need)
        for sh in (-1, 0):
            p2 = np.clip(pos + sh, 0, grp.shape[0] - 1)
            d = np.abs(sa + grp[p2] - tf) / tf
            if d.size:
                best = min(best, float(d.min()))
    return best


def density_mc(t, k, samples=400000, w_rel=0.01, seed=7):
    """隨機 k 子集和在 t 附近之密度（每單位絕對值）"""
    rng = random.Random(seed)
    tf = float(t)
    w = w_rel * tf
    hit = 0
    for _ in range(samples):
        idx = rng.sample(range(ND), k)
        s = float(sum(Gf[i] for i in idx))
        if abs(s - tf) <= w:
            hit += 1
    # 有界修正：只用命中，密度 = hit / (samples · 2w)
    return hit / (samples * 2 * w), hit


chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


CASE = [("s", "93.4"), ("c", "1273.0"), ("tau", "1776.86")]
rows = []
for name, m in CASE:
    t = mpf(m) / M0
    for k in range(2, 11):
        obs = best_for_k(t, k)
        if obs > 1:
            continue
        f, hit = density_mc(t, k, samples=(1500000 if name == "s" else 400000))
        N = math.comb(ND, k)
        if f <= 0:
            rows.append({"particle": name, "k": k, "N_k": N, "observed_rel": f"{obs:.3e}",
                         "density_at_t": "0", "mc_hits_in_window": hit,
                         "expected_min_rel": "n/a", "ratio_obs_over_exp": "n/a",
                         "note": "該 k 之子集和到不了 t（密度 0）⟹ 不參與比對"})
            continue
        exp_delta = (1.0 / (2 * N * f)) / float(t)   # 相對值
        rows.append({"particle": name, "k": k, "N_k": N, "observed_rel": f"{obs:.3e}",
                     "density_at_t": f"{f:.4f}", "mc_hits_in_window": hit,
                     "expected_min_rel": f"{exp_delta:.3e}",
                     "ratio_obs_over_exp": f"{obs / exp_delta:.3f}",
                     "p_value_under_null": f"{1 - math.exp(-obs / exp_delta):.4f}"})

valid = [r for r in rows if r["ratio_obs_over_exp"] != "n/a"]
s_rows = [r for r in valid if r["particle"] == "s"]
s_best = min(s_rows, key=lambda r: float(r["observed_rel"]))
C("s 之全域最佳（k ≤ 10）落在 6.42e−07 量級",
  abs(float(s_best["observed_rel"]) - 6.42e-07) < 1e-7, json.dumps(s_best, ensure_ascii=False))
C("s 之最佳點在零假設下 p > 0.01（不拒斥『巧合』）",
  float(s_best["p_value_under_null"]) > 0.01,
  f"p = {s_best['p_value_under_null']}｜obs/exp = {s_best['ratio_obs_over_exp']}")
C("s 全部有效 k（密度 > 0）之 p 皆 > 0.01",
  all(float(r["p_value_under_null"]) > 0.01 for r in s_rows),
  json.dumps({r["k"]: r["p_value_under_null"] for r in s_rows}, ensure_ascii=False))
C("c、τ 於 k ≤ 10 之密度全為 0（子集和到不了 t）⟹ 不可比，非反例",
  all(r["ratio_obs_over_exp"] == "n/a" for r in rows if r["particle"] in ("c", "tau")),
  "")

out = {
    "kind": "resolution_null_test",
    "question": "s 之 6.42e−07 分辨極限係結構抑或巧合",
    "null": "子集和無結構 ⟹ 最近距離期望 ≈ 1/(2·N_k·f_k(t))",
    "method": "obs(k) 由分組 MITM 精確求；f_k(t) 由 40 萬次隨機 k 子集在窗 1% t 內估密度",
    "rows": rows,
    "verdict": "pending",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
out["verdict"] = ("巧合（不能拒斥零假設）：s 之最佳子集和與 1/(2N_k f_k(t)) 同數量級，p > 0.01 ⟹ "
                  "格式之分辨極限係子集和計數所致，**不構成結構下界**"
                  if all(c["ok"] for c in chk) else "需再查")
with open(os.path.join(ROOT, "data", "31_resolution_null_test.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] 分辨極限 null test")
print("粒子   k      N_k        obs(rel)     f_k(t)    exp(rel)    obs/exp")
for r in rows:
    print(f"{r['particle']:4s} {r['k']:3d} {r['N_k']:11d}  {r['observed_rel']:>10s}  {r['density_at_t']:>8s}  "
          f"{r['expected_min_rel']:>10s}  {r['ratio_obs_over_exp']:>7s}")
print("\n判：", out["verdict"])
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
