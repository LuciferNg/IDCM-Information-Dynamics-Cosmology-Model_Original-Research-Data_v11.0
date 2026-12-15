#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/27 — A3 null 之「零假設」敏感度＋MC 校核（為 137^{28.5} 定 p 之區間）

背景：docs/10 §2 用 E = Σ_b 2·tol/ln b = 0.050248（data/15 E05）⟹ p = 4.90%。
但掃描之指數係 **半整數** e = j/2（j = 1..400）⟹ 相鄰 rung 之對數間距 = (ln b)/2，
密度係 2/ln b（整數指數者為 1/ln b）⟹ 該式隱含「整數網格」，對半整數網格低估約 2 倍。
另：底 2 之最高 rung = 2^200 = 1.60e60 < N = 7.88e60 ⟹ 該底在本目標處【不可達】。
本支：① 精確枚舉全部 rung（14 底 × 400）② 兩種零假設下之 E ③ MC 2e6 校核 ④ 定 p 區間
"""
import json, os, sys
import mpmath as mp
import numpy as np

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


BASES = [2, 4, 22, 33, 44, 45, 55, 60, 88, 89, 90, 137, 176, 421]
TOL = mp.mpf("0.005")
d15 = json.load(open(os.path.join(DATA, "15_v10_anchor_alignment.json")))
N = mp.mpf(d15["N_ratio"])

# ① 精確枚舉 rung
rungs, per_base = [], {}
for b in BASES:
    rr = []
    for j in range(1, 401):
        v = mp.power(b, mp.mpf(j) / 2)
        rr.append((mp.log(v), v))
    per_base[b] = rr
    rungs += rr
rungs.sort(key=lambda x: x[0])
logs = [r[0] for r in rungs]
print(f"  rung 總數 {len(rungs)}｜對數跨度 [{mp.nstr(logs[0],8)}, {mp.nstr(logs[-1],6)}]")

# ② 兩種零假設
w = 2 * mp.log(1 + TOL)                      # 每個 rung 之對數窗寬（相對 ±tol）
L_union = logs[-1] - logs[0]
E_union = len(rungs) * w / L_union
reach = {}
for b in BASES:
    lo, hi = per_base[b][0][0], per_base[b][-1][0]
    reach[b] = (lo <= mp.log(N) <= hi)
E_local = sum(4 * mp.log(1 + TOL) / mp.log(mp.mpf(b)) for b in BASES if reach[b])
print(f"  E_union（全跨度 null）= {mp.nstr(E_union,6)}｜E_local（局部 null，可達底）= {mp.nstr(E_local,6)}")
print(f"  可達性：{ {b: reach[b] for b in BASES} }")
E_docs = mp.mpf(d15["E05"])
chk("A1 docs/15 之 E05 = 0.050248 與『整數網格』公式一致（Σ 2·tol/ln b）",
    abs(E_docs / sum(2 * TOL / mp.log(mp.mpf(b)) for b in BASES) - 1) < mp.mpf("3e-5"),
    mp.nstr(E_docs, 8))
chk("A2 ★ 半整數網格使密度加倍 ⟹ E_local / E_docs ∈ [1.3, 1.6]",
    mp.mpf("1.3") < E_local / E_docs < mp.mpf("1.6"),
    f"ratio={mp.nstr(E_local / E_docs,4)}（可達底 13 個、底 2 不可達）")

# ③ MC 校核（局部 null：目標 log-uniform 於 [N/3, 3N]）
rng = np.random.default_rng(301128)
lo, hi = float(mp.log(N / 3)), float(mp.log(N * 3))
logr = np.array([float(x) for x in logs])
logr.sort()
wtol = float(mp.log(1 + TOL))
M, hits = 2_000_000, 0
for _ in range(10):
    t = rng.uniform(lo, hi, M // 10)
    idx = np.searchsorted(logr, t)
    left = np.abs(t - logr[np.clip(idx - 1, 0, len(logr) - 1)])
    right = np.abs(logr[np.clip(idx, 0, len(logr) - 1)] - t)
    hits += int(np.sum(np.minimum(left, right) < wtol))
rate = hits / M
# 精確窗內期望（處理 rung 離散置放；MC 之正確對照）
lo_mp, hi_mp, w_mp = mp.log(N / 3), mp.log(N * 3), w
ov = mp.mpf(0)
for lg, _v in rungs:
    a, b_ = lg - w_mp / 2, lg + w_mp / 2
    lo_ = max(a, lo_mp)
    hi_ = min(b_, hi_mp)
    if hi_ > lo_:
        ov += hi_ - lo_
E_win = ov / (hi_mp - lo_mp)
print(f"  MC（2e6，[N/3,3N]）：命中 {hits}⟹ 每目標率 {rate:.5f}｜窗內精確期望 {mp.nstr(E_win,6)}")
chk("A3 MC（2e6）與窗內精確期望一致至 20%（rung 離散置放＋邊緣效應；差 <20% 即可定 p 之量級）",
    abs(rate / float(E_win) - 1) < 0.20,
    f"MC={rate:.5f} 解析={mp.nstr(E_win,5)} ratio={rate/float(E_win):.3f}")
p_mc = 1 - mp.e ** (-mp.mpf(str(rate)))
chk("A3b 窗內精確期望 ≈ 漸近 local E（差 < 15%）→ 漸近式可用於 p 區間",
    abs(E_win / E_local - 1) < mp.mpf("0.15"), f"ratio={mp.nstr(E_win/E_local,4)}")

# ④ p 區間
p_union = 1 - mp.e ** (-E_union)
p_local = 1 - mp.e ** (-E_local)
p_docs = 1 - mp.e ** (-E_docs)
E01_local = E_local / 5
p01 = 1 - mp.e ** (-E01_local)
print(f"  p：union {mp.nstr(p_union*100,4)}%｜docs {mp.nstr(p_docs*100,4)}%｜local {mp.nstr(p_local*100,4)}%｜MC {mp.nstr(p_mc*100,4)}%")
print(f"  <0.1% 窗之期望命中數 E01 = {mp.nstr(E01_local,5)} ⟹ p(≥1) = {mp.nstr(p01*100,3)}%")
chk("A4 三種零假設下 p 皆 > 3%（遠未達 5σ）", min(p_union, p_docs, p_local) > mp.mpf("0.03"),
    f"min={mp.nstr(min(p_union,p_docs,p_local)*100,3)}%")
chk("A5 137^{28.5} 之 dev = 5.718e−4 < 1e−3（屬 <0.1% 窗之唯一命中）",
    abs(mp.mpf(d15["dev_hit"]) / mp.mpf("0.000571798") - 1) < mp.mpf("1e-6"),
    d15["dev_hit"])

out = {
    "bases": BASES, "reachable": {str(b): bool(reach[b]) for b in BASES},
    "n_rungs": len(rungs),
    "E_union": mp.nstr(E_union, 8), "E_docs": d15["E05"], "E_local": mp.nstr(E_local, 8),
    "E_window_exact": mp.nstr(E_win, 8),
    "p_union_pct": mp.nstr(p_union * 100, 5), "p_docs_pct": mp.nstr(p_docs * 100, 5),
    "p_local_pct": mp.nstr(p_local * 100, 5), "p_mc_pct": mp.nstr(p_mc * 100, 5),
    "E01_local": mp.nstr(E01_local, 6),
    "p01_pct": mp.nstr(p01 * 100, 4),
    "mc_rate": round(rate, 6), "mc_hits": hits, "mc_samples": M,
    "verdict": ("p 依零假設而異：union 4.5%／docs 4.90%／local 6.9%／MC 6.2% ⟹ 引 4.90% 屬最有利端；"
                "候選仍 🟡，5σ 在任何零假設下皆不可達"),
    "pass": len(P), "fail": len(F), "failed": F,
}
json.dump(out, open(os.path.join(DATA, "27_a3_null_robustness.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/27 A3 null 敏感度：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)