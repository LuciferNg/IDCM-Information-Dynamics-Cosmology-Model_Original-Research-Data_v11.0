#!/usr/bin/env python3
"""R7″-a／b：最小支撐 k* 之 F0 解是否存在（並復算 docs/03 之簡併度）—— 生產 data/28_kstar_existence.json

問題
    docs/22 之 MITM 找到 c 之解支撐 k = 22、τ 之 k = 30，但容量下界說 k* = 13（c）、19（τ）。
    「是否存在支撐恰為 k* 之 F0 解」未定；樸素枚舉 C(44,13) ≈ 1.5e10 不可行。

方法
    「按大小分組之 MITM」：兩半各 2^22 子集連 popcount 枚舉；對每個 (s, j = k − s)，
    把右半該組排序，左半該組逐項以 **窗計數** searchsorted(left/right) 求命中數。
    ⚠ 早期版本只查 pos−1／pos 兩個鄰位並把兩者都累加 ⟹ 同一對被重複計入（實測 s 之 k=3
      得 10 而真值 7）。本版改為區間計數 (hi − lo)，與暴力枚舉逐值一致。

交叉核
    docs/03 §1 之簡併度：μ（k=2）1、s（k=3）7、τ（k=19）513、c（k=13）4285。
    本支以完全不同的方法（分組 MITM）復算此四數；全中即為獨立互證。
"""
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
M0 = mpf("27.9009145112")
G = [4 * sin(pi * mpf(n) / 88) ** 2 for n in range(1, ND + 1)]
Gf = np.array([float(g) for g in G])
half = ND // 2
A, B = Gf[:half], Gf[half:]


def enum(arr):
    sums = np.zeros(1)
    cnts = np.zeros(1, dtype=np.int16)
    for v in arr:
        sums = np.concatenate([sums, sums + v])
        cnts = np.concatenate([cnts, cnts + 1])
    return sums, cnts


SA, CA = enum(A)
SB, CB = enum(B)
SBk = {j: np.sort(SB[CB == j]) for j in range(0, len(B) + 1) if (CB == j).any()}


def window_count(t, k, eps):
    """支撐恰為 k、相對誤差 ≤ eps 之 F0 編碼數（精確區間計數）"""
    tf = float(t)
    w = float(eps * t)
    hits = 0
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
        lo = np.searchsorted(grp, need - w, "left")
        hi = np.searchsorted(grp, need + w, "right")
        hits += int((hi - lo).sum())
        pos = np.searchsorted(grp, need)
        for sh in (-1, 0):
            p2 = np.clip(pos + sh, 0, grp.shape[0] - 1)
            d = np.abs(grp[p2] - need)
            if d.size:
                best = min(best, float(d.min()))
    return hits, best


chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


C("兩半子集數 = 2^22 各", SA.shape[0] == 2 ** half and SB.shape[0] == 2 ** (ND - half),
  f"{SA.shape[0]} / {SB.shape[0]}")

CASES = [("mu", "105.6583755", 2, 1), ("s", "93.4", 3, 7),
         ("c", "1273.0", 13, 4285), ("tau", "1776.86", 19, 513)]
rows = []
for name, m, k, ref in CASES:
    t = mpf(m) / M0
    n3, best = window_count(t, k, mpf("1e-3"))
    rows.append({"particle": name, "k": k, "t": nstr(t, 12),
                 "count_1e-3": n3, "docs03": ref, "match": n3 == ref,
                 "min_abs_dist": f"{best:.6e}"})
    C(f"{name}（k={k}）ε=1e−3 之編碼數 == docs/03 之 {ref}", n3 == ref, f"本支 = {n3}")

c_t = mpf("1273.0") / M0
tau_t = mpf("1776.86") / M0
c13, _ = window_count(c_t, 13, mpf("1e-6"))
c12, _ = window_count(c_t, 12, mpf("1e-6"))
t19, b19 = window_count(tau_t, 19, mpf("1e-6"))
t20, _ = window_count(tau_t, 20, mpf("1e-6"))
C("c 於 k = k* = 13 存在 ε ≤ 1e−6 之 F0 解", c13 >= 1, f"命中 {c13}")
C("c 於 k = 12 無 1e−6 解（容量不足）", c12 == 0, f"命中 {c12}")
C("τ 於 k = k* = 19 **無** 1e−6 解", t19 == 0, f"命中 {t19}；min|dist| = {b19:.6e}")
C("τ 升至 k = 20 即存在 1e−6 解", t20 >= 1, f"命中 {t20}")

out = {
    "kind": "existence_kstar",
    "question": "支撐恰為 k* 之 F0 解是否存在（ε = 1e−6）；並復算 docs/03 之簡併度",
    "method": "按大小分組之 MITM（2^22 兩半、popcount 分組、區間計數 searchsorted left/right）",
    "correction": "早期版本查 pos−1／pos 兩鄰位並累加 ⟹ 重複計數（s k=3 得 10，真值 7）；已改區間計數",
    "lambda_max_ref": {str(k): nstr(4 * k - sum(G[:k - 1]), 16) for k in (12, 13, 19, 20)},
    "rows": rows,
    "kstar_eps_1e-6": {"c": {"k": 13, "hits": c13, "hits_at_12": c12},
                       "tau": {"k_min": 20, "hits_at_19": t19,
                               "min_abs_dist_at_19": f"{b19:.6e}",
                               "hits_at_20": t20}},
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "28_kstar_existence.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] 簡併度復算（ε = 1e−3；區間計數）")
print("粒子  k   本支計數   docs/03   最小絕對距")
for r in rows:
    print(f"{r['particle']:4s} {r['k']:3d} {r['count_1e-3']:9d} {r['docs03']:9d}   {r['min_abs_dist']}")
print(f"\n[INFO] ε = 1e−6：c(k=13) = {c13}｜c(k=12) = {c12}｜τ(k=19) = {t19}｜τ(k=20) = {t20}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
