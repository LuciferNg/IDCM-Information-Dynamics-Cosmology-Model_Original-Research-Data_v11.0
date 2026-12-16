#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M41 scripts/11 — R7：F1b 近退化之定位（成因未定理化）

五項診斷：
 D1 穩健性：60 dps 與 120 dps 之隙完全一致 ⟹ 非求解器偽影
 D2 對稱性：最小 6 個近對，全部係 R0（i↦−i）宇稱對（宇稱 −1 與 +1）
 D3 局部化：每對之 mass@11ℤ 相同至 3 位 ⟹ 同一局部化扇區
 D4 代數性：S = λ₁+λ₂、P = λ₁λ₂ 之 PSLQ（[1,φ,S]、[1,φ,P]，maxcoeff 1e18）皆無解
            ⟹ 唔係「小高度二次因子」型退化
 D5 扇區譜：R0 分 ± 扇區（維 45／43），比較排序譜之逐對差 ⟹ 近等譜程度
輸出：data/11_r7_near_degeneracy.json、logs/11.txt
"""
import json
import os
import sys

import mpmath as mp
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


def build(grading="orb", dps=60):
    mp.mp.dps = dps
    PHI = (1 + mp.sqrt(5)) / 2
    a = C.GRADINGS[grading]
    d = [PHI ** int(x) for x in a]
    B = C.GEN["K"]
    M = mp.matrix(N, N)
    for i in range(N):
        for j in range(N):
            if B[i, j]:
                M[i, j] = d[i] * mp.mpf(int(B[i, j])) * d[j]
    return M


say("=" * 96)
say("M41 scripts/11 — R7：F1b（orb grading）近退化之定位")
say("=" * 96)

# ---------- D1 穩健性 ----------
say("\n[D1] 60 vs 120 dps")
res = {}
for dps in (60, 120):
    M = build("orb", dps)
    w = mp.eigsy(M, eigvals_only=True)
    ws = sorted(w[i] for i in range(N))
    scale = ws[-1]
    gaps = sorted((ws[i + 1] - ws[i]) / scale for i in range(N - 1))
    res[dps] = {"min3": [mp.nstr(g, 8) for g in gaps[:3]], "scale": mp.nstr(scale, 12)}
    say(f"     dps={dps}: min3 隙／scale = {res[dps]['min3']}")
chk("D1", res[60]["min3"] == res[120]["min3"],
    f"兩精度之最小三個隙逐位相同 ⟹ 近退化係【真實】，非 eigensolver 偽影（{res[60]['min3']}）")

# ---------- D2/D3/D4 ----------
mp.mp.dps = 60
PHI = (1 + mp.sqrt(5)) / 2
M = build("orb", 60)
w, Q = mp.eigsy(M)
wv = [w[i] for i in range(N)]
order = sorted(range(N), key=lambda i: wv[i])
ws = [wv[i] for i in order]
scale = ws[-1]
pairs = sorted(range(N - 1), key=lambda k: ws[k + 1] - ws[k])[:6]


def parity(idx):
    v = [Q[i, order[idx]] for i in range(N)]
    pv = [v[(-i) % N] for i in range(N)]
    return sum(v[i] * pv[i] for i in range(N)) / sum(x * x for x in v)


def mass11(idx):
    v = [Q[i, order[idx]] for i in range(N)]
    return sum(v[i] ** 2 for i in range(0, N, 11)) / sum(x * x for x in v)


rows = []
for k in pairs:
    l1, l2 = ws[k], ws[k + 1]
    r1 = mp.pslq([mp.mpf(1), PHI, l1 + l2], maxcoeff=10 ** 18, maxsteps=10 ** 7)
    r2 = mp.pslq([mp.mpf(1), PHI, l1 * l2], maxcoeff=10 ** 18, maxsteps=10 ** 7)
    rows.append({"gap_rel": mp.nstr((l2 - l1) / scale, 6),
                 "lam": mp.nstr(l1, 12),
                 "parity": (mp.nstr(parity(k), 3), mp.nstr(parity(k + 1), 3)),
                 "mass11": (mp.nstr(mass11(k), 4), mp.nstr(mass11(k + 1), 4)),
                 "pslq_S": bool(r1), "pslq_P": bool(r2)})
    say(f"     gap={rows[-1]['gap_rel']:>11}｜λ ≈ {rows[-1]['lam']:>16}｜宇稱 {rows[-1]['parity']}"
        f"｜mass@11ℤ {rows[-1]['mass11']}｜PSLQ(S)={rows[-1]['pslq_S']} PSLQ(P)={rows[-1]['pslq_P']}")

chk("D2", all(abs(float(r["parity"][0]) + 1) < 1e-6 and abs(float(r["parity"][1]) - 1) < 1e-6 for r in rows),
    "最小 6 對全部係 R0 宇稱對（−1／+1）⟹ 近退化發生在【兩個宇稱扇區之間】")
chk("D3", all(abs(float(r["mass11"][0]) - float(r["mass11"][1])) < 0.01 for r in rows),
    "每對之 mass@11ℤ 相同至 3 位 ⟹ 兩態局部化於同一扇區")
chk("D4", not any(r["pslq_S"] or r["pslq_P"] for r in rows),
    "S、P 皆無小高度 ℚ(φ)-關係（maxcoeff 1e18）⟹ 唔係小高度二次因子型退化")

# ---------- D5 扇區譜 ----------
say("\n[D5] R0 分扇區（維 45／43）之排序譜比較")
# 宇稱基：固定點 i ∈ {0,44}；其餘 ±i 配對
plus_cols, minus_cols = [], []
for i in range(N):
    j = (-i) % N
    if i == j:
        plus_cols.append(i)
    elif i < j:
        plus_cols.append(("pair", i, j))
        minus_cols.append(("pair", i, j))
say(f"     固定點 = {[i for i in range(N) if (-i) % N == i]}｜dim(+) = {len(plus_cols)}｜dim(−) = {len(minus_cols)}")


def sector_spectrum(sign):
    cols = []
    src = plus_cols if sign > 0 else [c for c in plus_cols if not isinstance(c, int)]
    for c in src:
        v = [0.0] * N
        if isinstance(c, int):
            v[c] = 1.0
            cols.append(v)
        else:
            i, j = c[1], c[2]
            v[i] = 1 / 2 ** 0.5
            v[j] = sign / 2 ** 0.5
            cols.append(v)
    U = np.array(cols, dtype=float).T                     # N × d
    Mn = np.array([[float(M[i, j]) for j in range(N)] for i in range(N)])
    A = U.T @ Mn @ U
    return np.sort(np.linalg.eigvalsh((A + A.T) / 2))


sp = sector_spectrum(+1)
sm = sector_spectrum(-1)
say(f"     dim(+) = {sp.size}｜dim(−) = {sm.size}")
n = min(sp.size, sm.size)
dev = np.abs(sp[:n] - sm[:n]) / max(abs(sp).max(), 1e-30)
say(f"     逐對相對差：median = {np.median(dev):.3e}｜min = {dev.min():.3e}｜max = {dev.max():.3e}")
say(f"     差 < 1e−12 之對數 = {int((dev < 1e-12).sum())}／{n}；< 1e−6 之對數 = {int((dev < 1e-6).sum())}／{n}")
chk("D5", float(np.median(dev)) > 1e-6,
    f"兩扇區【非】等譜（median 相對差 {np.median(dev):.2e}）⟹ 近退化係局部現象（譜之上端），非全譜簡併")

npass = sum(1 for c in CHECKS if c["pass"])
say("\n" + "=" * 96)
say("判：R7 = 🟡 已定位、未定理化 —— 近退化係 R0 宇稱對、局部化相同、無小高度代數關係；")
say("     兩扇區非等譜 ⟹ 屬該 weighting 之局部近重合，對判詞無影響（F1b 已死於 T1′）。")
say(f"RESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "11_r7_near_degeneracy.py", "robustness": res, "pairs": rows,
           "sector": {"dim_plus": int(sp.size), "dim_minus": int(sm.size),
                      "median_rel_dev": float(np.median(dev)), "min": float(dev.min()),
                      "max": float(dev.max()), "n_below_1e-12": int((dev < 1e-12).sum())},
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "11_r7_near_degeneracy.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "11.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/11_r7_near_degeneracy.json｜logs/11.txt")
sys.exit(0 if npass == len(CHECKS) else 1)