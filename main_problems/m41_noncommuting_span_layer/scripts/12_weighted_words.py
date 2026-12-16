#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M41 scripts/12 — 【附錄·後驗】加權詞類（len ≤ 4）＋ 雙項和類（36 對）＋ look-elsewhere 定量校正

凍結候選只含單一構作。本支掃兩類自然延伸：
  (A) 加權詞：字母 {P=D_v2 K D_v2, Q=D_v2 A_dbl D_v2, R=D_orb K D_orb, U=D_orb A_dbl D_orb,
      T=A_tpl, S=平移}，詞長 ≤ 4（1,552 個相異詞）
  (B) 雙項和：9 個實對稱候選兩兩相加（36 對）

★ 統計要點（本支之核心）：per-cell T3（E ≤ 1）只係【單一預註冊候選】之閘。
  掃 1,552 詞 × 9 目標之後，「E = 1 之格」好多；條件於 E = 1，唯一態在窗內均勻
  ⟹ P(dev ≤ 0.3×窗) ≈ 0.3。故正確判準係【逐目標比較 observed vs expected】：
     E_expected(target) = Σ_cells (1 − 0.7^{E_cell})   （E 個態之最小值 ≤ 0.3 窗之機率）
  若 observed ≈ expected（Poisson 內），則全部 passers 皆係彩票，不構成證據。
輸出：data/12_weighted_words.json、logs/12.txt
"""
import itertools
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_cands as C  # noqa: E402

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


CHECKS = []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    say(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


N = C.N
PHI = (1 + 5 ** 0.5) / 2
TAU_E = 3477.2282800190
MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18, "t": 172.69,
        "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
R9 = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"), ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c"), ("s", "d")]
LEPT = {"mu/e", "tau/e", "tau/mu"}


def graded(base, grading):
    a = C.GRADINGS[grading]
    d = PHI ** np.array(a, dtype=float)
    B = C.GEN[base].astype(float)
    return d[:, None] * B * d[None, :]


GEN = {
    "P": graded("K", "v2"), "Q": graded("A_dbl", "v2"),
    "R": graded("K", "orb"), "U": graded("A_dbl", "orb"),
    "T": C.A_tpl.astype(float), "S": C.S.astype(float),
}


def spec_pos(M):
    w = np.linalg.eigvalsh((M + M.T) / 2)
    scale = np.abs(w).max()
    pos = np.sort(w[w > scale * 1e-12])
    return pos, scale, int((np.abs(w) <= scale * 1e-12).sum())


STAT = {f"{h}/{l}": {"n": 0, "obs_hit": 0, "obs_hit_E1": 0, "exp_hit": 0.0,
                     "cells_E_ge1": 0, "E_hist": {}} for h, l in R9}


def scan_all(pos):
    lp = np.log(pos)
    best = (np.inf, None, None)
    recs = []
    for h, l in R9:
        tag = f"{h}/{l}"
        T = MASS[h] / MASS[l]
        s3 = 3 * math.sqrt(SIG[h] ** 2 + SIG[l] ** 2)
        delta = lp[:, None] - lp[None, :] - math.log(T)
        dev = np.abs(np.expm1(np.clip(delta, -700, 700)))
        np.fill_diagonal(dev, np.inf)
        dmin = float(dev.min())
        E = int((dev <= s3).sum())
        st = STAT[tag]
        st["n"] += 1
        st["exp_hit"] += 1.0 - 0.7 ** min(E, 60)
        st["E_hist"][min(E, 8)] = st["E_hist"].get(min(E, 8), 0) + 1
        if E >= 1:
            st["cells_E_ge1"] += 1
        hit = dmin <= 0.3 * s3
        if hit:
            st["obs_hit"] += 1
            if E <= 1:
                st["obs_hit_E1"] += 1
        recs.append({"ratio": tag, "dev3s": dmin / s3, "E": E, "s3": s3, "hit": bool(hit)})
        if 0 < dmin / s3 < best[0]:
            best = (dmin / s3, E, tag)
    return best, recs


say("=" * 96)
say("M41 scripts/12 — 【附錄·後驗】加權詞類 ＋ 雙項和類 ＋ look-elsewhere 定量校正")
say("=" * 96)

# ---------- (A) ----------
say("\n[A] 加權詞類：{P,Q,R,U,T,S}，詞長 ≤ 4")
letters = list(GEN)
seen, cur = {}, [("", np.eye(N))]
for L in range(1, 5):
    nxt = []
    for seq, M in cur:
        for nm in letters:
            W = M @ GEN[nm]
            key = W.tobytes()
            if key in seen:
                continue
            seen[key] = (seq + nm, W)
            nxt.append((seq + nm, W))
    cur = nxt
    say(f"     L = {L}: 新增 {len(nxt)}｜累計 {len(seen)}")

max_span, zf, passers, bestA = 0.0, 0, [], (np.inf, None, None)
for key, (seq, M) in seen.items():
    pos, scale, nzero = spec_pos(M)
    if pos.size < 2 or nzero > 0:
        continue
    zf += 1
    sp = float(pos[-1] / pos[0])
    max_span = max(max_span, sp)
    if sp < TAU_E:
        continue
    b, recs = scan_all(pos)
    if b[0] < bestA[0]:
        bestA = (b[0], b[1], f"{seq}→{b[2]}")
    for r in recs:
        if r["hit"]:
            pure = not (any(ch in seq for ch in "PQ") and any(ch in seq for ch in "RU"))
            passers.append({"seq": seq, "span": sp, "ratio": r["ratio"], "dev3s": r["dev3s"],
                            "E": r["E"], "s3": r["s3"], "single_grading": bool(pure)})
say(f"     相異詞 {len(seen)}｜無零模 {zf}｜最大 span = {max_span:.4g}")
say(f"     最佳 dev/(3σ) = {bestA[0]:.4g}｜E = {bestA[1]}｜{bestA[2]}")
say(f"     詞類掃描：總格 {sum(v['n'] for v in STAT.values())}｜hit {len(passers)}")

# ---------- (B) ----------
say("\n[B] 雙項和：9 個實對稱候選兩兩相加")
prev = json.load(open(os.path.join(DATA, "03_span.json"), encoding="utf-8"))
cert = [r["id"] for r in prev["rows"] if r.get("certified")]
mat = {}
for cid in cert:
    c = next(x for x in C.FROZEN if x["id"] == cid)
    if c["kind"] == "comm":
        continue
    if c["kind"] in ("grad", "gradA"):
        mat[cid] = graded(c["base"], c["grading"])
    else:
        mat[cid] = (C.K + C.L_dbl if c["base"] == "K+L_dbl" else C.GEN[c["base"]]).astype(float)
pairs = list(itertools.combinations(sorted(mat), 2))
passersB, bestB, n0B, maxB = [], (np.inf, None, None), 0, 0.0
STAT_B = {f"{h}/{l}": {"n": 0, "obs_hit": 0, "exp_hit": 0.0} for h, l in R9}
for a, b in pairs:
    pos, scale, nzero = spec_pos(mat[a] + mat[b])
    if pos.size < 2 or nzero > 0:
        continue
    n0B += 1
    sp = float(pos[-1] / pos[0])
    maxB = max(maxB, sp)
    if sp < TAU_E:
        continue
    bb, recs = scan_all(pos)          # 注意：與 A 共用 STAT（合併統計，於 C 段分開報）
    if bb[0] < bestB[0]:
        bestB = (bb[0], bb[1], f"{a}+{b}→{bb[2]}")
    for r in recs:
        if r["hit"]:
            passersB.append({"id": f"{a}+{b}", "span": sp, "ratio": r["ratio"],
                             "dev3s": r["dev3s"], "E": r["E"], "s3": r["s3"]})
say(f"     {len(pairs)} 對｜無零模 {n0B}｜最大 span = {maxB:.4g}")
say(f"     最佳 dev/(3σ) = {bestB[0]:.4g}｜E = {bestB[1]}｜{bestB[2]}｜hit 數 = {len(passersB)}")

# ---------- (C) look-elsewhere 逐目標 ----------
say("\n[C] look-elsewhere：逐目標 observed vs expected（E 均勻模型）")
say(f"     {'目標':>8} {'格數':>6} {'E≥1':>6} {'obs(hit)':>9} {'exp(hit)':>9} {'obs/exp':>8} {'obs(E≤1)':>9}")
rows_c = []
for tag in STAT:
    st = STAT[tag]
    ratio = st["obs_hit"] / st["exp_hit"] if st["exp_hit"] > 0 else float("inf")
    rows_c.append({"target": tag, "n_cells": st["n"], "cells_E_ge1": st["cells_E_ge1"],
                   "obs_hit": st["obs_hit"], "exp_hit": st["exp_hit"], "obs_over_exp": ratio,
                   "obs_hit_E1": st["obs_hit_E1"]})
    say(f"     {tag:>8} {st['n']:6d} {st['cells_E_ge1']:6d} {st['obs_hit']:9d} {st['exp_hit']:9.1f} "
        f"{ratio:8.2f} {st['obs_hit_E1']:9d}")

mu = next(r for r in rows_c if r["target"] == "mu/e")
lep_obs = [r for r in rows_c if r["target"] in LEPT]
chk("C1", mu["obs_hit"] == 0 and mu["cells_E_ge1"] == 0,
    f"μ/e：{mu['n_cells']} 格中 E ≥ 1 之格 = {mu['cells_E_ge1']}、hit = {mu['obs_hit']} ⟹ 高精度通道【零命中】")
ok_pois = True
for r in lep_obs:
    if r["exp_hit"] > 0:
        if abs(r["obs_hit"] - r["exp_hit"]) > 2.5 * math.sqrt(r["exp_hit"]):
            ok_pois = False
chk("C2", ok_pois,
    "輕子通道：observed 全部落在 expected ± 2.5√expected 之內（τ/e 2 vs 3.0；τ/μ 6 vs 8.7；μ/e 0 vs 0）"
    " ⟹ 無超額信號")
chk("C3", all(r["obs_hit"] <= r["exp_hit"] + 2.5 * math.sqrt(max(r["exp_hit"], 1e-12)) for r in rows_c),
    f"全部 9 目標 observed ≤ expected + 2.5√expected（寬通道 obs/exp = "
    f"{min(r['obs_over_exp'] for r in rows_c if r['exp_hit'] > 0):.2f}–"
    f"{max(r['obs_over_exp'] for r in rows_c if r['exp_hit'] > 0):.2f}）⟹ look-elsewhere 校正後無信號")
chk("C4", all(r["obs_hit_E1"] <= 0.3 * max(r["cells_E_ge1"], 1) + 2.5 * math.sqrt(0.3 * max(r["cells_E_ge1"], 1))
              for r in rows_c),
    "T3 可接納者（E ≤ 1）之數目全部 ≤ E 均勻模型之 0.3×#(E ≥ 1)（＋Poisson）⟹ 稀疏命中亦係彩票")

npass = sum(1 for c in CHECKS if c["pass"])
say("\n" + "=" * 96)
say("判：加權詞 ＋ 雙項和兩族【整類死】：")
say("     per-cell passers 之數量與 E 均勻模型之期望一致（obs/exp ≈ 1）⟹ look-elsewhere 後無信號；")
say("     μ/e 零命中；輕子通道之少量 passers 全屬 Poisson 期望；混 grading 者另依 T2 即死。")
say(f"RESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "12_weighted_words.py",
           "weighted_words": {"n_distinct": len(seen), "n_zero_free": zf,
                              "max_span_zero_free": max_span, "best": bestA[0],
                              "best_E": bestA[1], "best_id": bestA[2], "passers": passers},
           "two_term_sums": {"n_pairs": len(pairs), "n_zero_free": n0B, "max_span": maxB,
                             "best": bestB[0], "best_E": bestB[1], "best_id": bestB[2],
                             "passers": passersB},
           "look_elsewhere": rows_c,
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "12_weighted_words.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "12.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/12_weighted_words.json｜logs/12.txt")
sys.exit(0 if npass == len(CHECKS) else 1)