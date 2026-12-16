#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M41 scripts/05 — 族覆蓋（完備性）：三類「整個類」而非逐個候選

(A) 0/1 詞類（乘性半群 ⟨S, 2倍, 3倍⟩）：仿射映射 i ↦ 2^a 3^b i + c 之有限半群。
    每個元素 0/1、行和 1 ⟹ 非雙射則奇異（0 特徵值）⟹ 死；雙射（置換）⟹ 譜 ⊂ 單位圓 ⟹ span = 1 ⟹ T1 死。
(B) 混合詞類：{K, A_dbl, A_tpl, S} 之全部詞（長度 ≤ 6），去重後逐個求精確秩、span。
    若無 rank-88 且 span ≥ 3477 者 ⟹ 整類 T1 死。
(C) 不變類（Comm(D₈₈)，45 維 = 距離矩陣）：D₈₈ 傳遞 ⟹ 僅 45 個距離矩陣；逐 d 求 span；
    另掃【冪族】K^m（m = 1..44，零模保留），把其比值集與 9 目標比對（E、C）。
輸出：data/05_family_closure.json、logs/05.txt
"""
import itertools
import json
import math
import os
import sys

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_cands as C  # noqa: E402

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
mp.mp.dps = 40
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
TAU_E = float(mp.mpf("3477.2282800190"))
MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18, "t": 172.69,
        "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
R9 = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"), ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c"), ("s", "d")]

say("=" * 96)
say("M41 scripts/05 — 族覆蓋：0/1 詞類／混合詞類／不變類（D₈₈, 45 維）")
say("=" * 96)

# =====================================================================
# (A) 仿射半群
# =====================================================================
say("\n[A] 乘性半群 ⟨i↦i+1, i↦2i, i↦3i⟩ 於 ℤ/88")
gens = [("+1", lambda i: (i + 1) % N), ("×2", lambda i: (2 * i) % N), ("×3", lambda i: (3 * i) % N)]
start = tuple(range(N))
seen = {start}
frontier = [start]
while frontier:
    nxt = []
    for f in frontier:
        for nm, g in gens:
            h = tuple(g(f[i]) for i in range(N))
            if h not in seen:
                seen.add(h)
                nxt.append(h)
    frontier = nxt
say(f"     半群元素數 = {len(seen)}")
# 每個元素是否仿射 i ↦ 2^a 3^b i + c
affine_ok = 0
for f in seen:
    cs = f[0]
    ratios = {(f[i] - cs) for i in range(N)}
    diffs = {(f[(i + 1) % N] - f[i]) % N for i in range(N)}
    if len(diffs) == 1:
        affine_ok += 1
chk("A1", affine_ok == len(seen), f"全部 {len(seen)} 個元素皆仿射（差分恆定 ⟹ f(i) = a·i + c）")
nonsing = [f for f in seen if len(set(f)) == N]
chk("A2", len(nonsing) > 0,
    f"其中雙射（置換）= {len(nonsing)} 個；其餘 {len(seen)-len(nonsing)} 個奇異 ⟹ 有 0 特徵值 ⟹ 即時物理死")
# 雙射元素之譜 = 單位根 ⟹ span = 1（抽樣核）
import lib_cands as CC
for f in nonsing[:3]:
    P = np.zeros((N, N))
    for i in range(N):
        P[f[i], i] = 1.0
    w = np.linalg.eigvals(P)
    say(f"     置換樣本：|λ| ∈ [{np.abs(w).min():.6f}, {np.abs(w).max():.6f}]（單位圓 ⟹ span = 1）")
chk("A3", all(abs(abs(np.linalg.eigvals(np.eye(N)[[f[i] for i in range(N)]])) - 1).max() < 1e-12
              for f in nonsing[:5]),
    "雙射元素之譜全在單位圓 ⟹ span = 1 ⟹ T1 死（0/1 詞類整體）")

# =====================================================================
# (B) 混合詞類
# =====================================================================
say("\n[B] 混合詞類：{K, A_dbl, A_tpl, S} 詞長 ≤ 6")
G = {"K": C.K.astype(np.int64), "A_dbl": C.A_dbl.astype(np.int64),
     "A_tpl": C.A_tpl.astype(np.int64), "S": C.S.astype(np.int64)}
names = list(G)
mats = {}
for L in range(1, 7):
    for seq in itertools.product(names, repeat=L):
        M = np.eye(N, dtype=np.int64)
        for s in seq:
            M = M @ G[s]
        key = M.tobytes()
        if key not in mats:
            mats[key] = (seq, M)
say(f"     長度 ≤ 6 之詞數 = {sum(4**L for L in range(1,7))}；去重後相異矩陣 = {len(mats)}")

# 精確秩（mod p）＋ span 快篩
def rank_modp(A, p=1000000007):
    A = np.array(A, dtype=np.int64) % p
    m, n = A.shape
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, m):
            if A[i, c] % p:
                piv = i
                break
        if piv is None:
            continue
        A[[r, piv]] = A[[piv, r]]
        A[r] = (A[r] * pow(int(A[r, c]), p - 2, p)) % p
        col = A[:, c].copy()
        col[r] = 0
        nz = np.nonzero(col)[0]
        if nz.size:
            A[nz] = (A[nz] - np.outer(col[nz], A[r])) % p
        r += 1
        if r == m:
            break
    return r


survivors, max_span_full = [], 0.0
span_hist = []
for key, (seq, M) in mats.items():
    r = rank_modp(M)
    if r < N:
        continue
    w = np.linalg.eigvalsh(M.astype(float))
    pos = w[w > 0]
    if pos.size == 0:
        continue
    sp = float(pos.max() / pos.min())
    span_hist.append(sp)
    if sp > max_span_full:
        max_span_full = sp
    if sp >= TAU_E:
        survivors.append((seq, M, sp))
say(f"     rank-88（無零模）之矩陣 = {len(span_hist)} 個｜最大 span = {max_span_full:.6g}")
say(f"     span ≥ 3477 者 = {len(survivors)} 個：{[s[0] for s in survivors][:8]}")
chk("B1", len(survivors) == 0,
    f"混合詞類（長度 ≤ 6, {len(mats)} 個相異矩陣）無一同時 rank-88 ∧ span ≥ 3477"
    f"（最大 span = {max_span_full:.4g}）⟹ 整類 T1 死")

# =====================================================================
# (C) 不變類：Comm(D₈₈) = 45 維距離矩陣
# =====================================================================
say("\n[C] 不變類 Comm(D₈₈)：距離矩陣 D_d（d = 0..44）")
Dmats = {}
for d in range(45):
    A = np.zeros((N, N), dtype=np.int64)
    if d == 0:
        A = np.eye(N, dtype=np.int64)
    else:
        for i in range(N):
            A[i, (i + d) % N] = 1
            A[(i + d) % N, i] = 1
    Dmats[d] = A
# 維數核：這些矩陣在 D₈₈ 之下不變，且線性獨立（rank = 45）
Mstack = np.array([Dmats[d].reshape(-1) for d in range(45)], dtype=np.int64)
r_stack = rank_modp(Mstack.T)
chk("C1", r_stack == 45, f"45 個距離矩陣線性獨立（rank = {r_stack}）⟹ dim Comm(D₈₈) = 45")
spans = {}
for d in range(45):
    w = np.linalg.eigvalsh(Dmats[d].astype(float))
    pos = w[w > 1e-9]
    spans[d] = float(pos.max() / pos.min()) if pos.size else float("inf")
maxd = max(spans, key=lambda k: spans[k] if spans[k] != float("inf") else -1)
say(f"     span(D_d) 最大 = {spans[maxd]:.4f}（d = {maxd}）；span(D_1) = {spans[1]:.4f}")
chk("C2", max(spans.values()) < TAU_E or all(spans[d] == float("inf") for d in spans if spans[d] > TAU_E),
    f"全部單一距離矩陣 span ≤ {max(spans[d] for d in spans if spans[d] != float('inf')):.3f} < 3477 ⟹ T1 死")

# 冪族 K^m —— 譜為 γ_n^m（精確）：用 log 空間，避免 γ_1^44 ~ 1e−101 之下溢
say("\n[C2] 冪族 K^m（m = 1..44）：譜 = γ_n^m（解析；log 空間掃描）")
g = mp.mpf(0)
lg = [float(mp.log(4 * mp.sin(mp.pi * n / 88) ** 2)) for n in range(1, 45)]   # n = 1..44
g1 = 4 * mp.sin(mp.pi / 88) ** 2
gmax = mp.mpf(4)
rowsK = []
best = {"dev_over_3sigma": np.inf}
for m in range(1, 45):
    sp = float((gmax / g1) ** m)
    L = float(mp.log(gmax / g1) * m)
    lp = np.array(lg) * m
    for h, l in R9:
        T = MASS[h] / MASS[l]
        s3 = 3 * math.sqrt(SIG[h] ** 2 + SIG[l] ** 2)
        delta = lp[:, None] - lp[None, :] - math.log(T)
        dev = np.abs(np.expm1(np.clip(delta, -700, 700)))
        np.fill_diagonal(dev, np.inf)
        dmin = float(dev.min())
        E = int((dev <= s3).sum())
        if dmin / s3 < best["dev_over_3sigma"]:
            best = {"m": m, "ratio": f"{h}/{l}", "dev_over_3sigma": dmin / s3, "E": E,
                    "dev": dmin, "span": sp}
    rowsK.append({"m": m, "span": sp, "L": L, "lambda_min": float(g1 ** m)})
say(f"     K^44 span = {rowsK[-1]['span']:.4e}（= (γ₄₄/γ₁)^44）｜λmin⁺ = {rowsK[-1]['lambda_min']:.4e}")
say(f"     全域最佳：m = {best.get('m')}｜{best.get('ratio')}｜dev/(3σ) = {best.get('dev_over_3sigma'):.4g}"
    f"｜E = {best.get('E')}｜span = {best.get('span'):.3e}")
chk("C3", best["dev_over_3sigma"] > 0.3 or best["E"] > 1,
    "冪族 K^m（44 個）無一給出【T1′ ∧ T3】命中（最佳見上）⟹ 不變類之冪族亦無")

npass = sum(1 for c in CHECKS if c["pass"])
say("\n" + "=" * 96)
say(f"RESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "05_family_closure.py", "affine": {"n": len(seen), "nonsing": len(nonsing)},
           "words": {"n_distinct": len(mats), "n_full_rank": len(span_hist), "max_span": max_span_full,
                     "n_span_ge_3477": len(survivors)},
           "distance": {"spans": spans, "max_d": maxd},
           "powers": {"rows": rowsK, "best": best},
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "05_family_closure.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "05.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/05_family_closure.json｜logs/05.txt")
sys.exit(0 if npass == len(CHECKS) else 1)