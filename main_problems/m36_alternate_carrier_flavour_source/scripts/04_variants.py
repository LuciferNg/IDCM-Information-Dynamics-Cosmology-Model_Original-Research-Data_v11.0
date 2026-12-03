#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M36 scripts/04 — T4 剛性：環 N × 層 K × 讀法 r 全格報表

事前聲明（docs/01 §三 T4，跑前凍結）：
  N = 88（正典；88 = 2N_d，A₅ orbit 錨）
  N = 90（正典；Dirichlet N=44 之鏈譜，M12 R19）
  N = 176（⚠ 加倍延拓：γ_n(88) ≡ γ̃_2n(176) 精確；非正典，只作穩健性）
  K = 34（正典）／21（M26 scripts/11 之變體）
  r = 1（λ = m）／1/2（λ = m²）
判（跑前凍結）：
  U1  每個 cell 報 R8/R9 pass 數 ＋ 每個比之 dev/(3σ)。
  U2  「排除」之宣稱只在 N ∈ {88, 90}（有結構錨）內有效；176 只可作穩健性。
  U3  若 8/8 只在 176 出現 ⟹ 該「成立」屬非正典環，不得升格（M26 docs/10 N3 判死）。
  U4  C6 之 9 模式集 P 由 88-cycle 諧波條件定義 ⟹ N=90 之格【不適用】（明示，不填數）。
自審：
  S1  N=88, K=34, r=1 之 C0 cell 必須重現 scripts/02 之 C0（逐比 dev/(3σ)，容差 1e-9）。
  S2  N=90 之 γ₁ = 0.00487189948035（M12 R19 已公布值，12 位）。

執行：/usr/bin/python3 scripts/04_variants.py
輸出：data/04_variants.json、logs/04.txt
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18, "t": 172.69,
        "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
R8 = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"), ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]
R9 = R8 + [("s", "d")]
LOGP = math.log((1 + math.sqrt(5)) / 2)
LEGAL = {88: "✅ 正典（88=2N_d，A₅ orbit 錨）", 90: "✅ 正典（Dirichlet N=44；M12 R19）",
         176: "⚠ 加倍延拓（非正典；M26 docs/10 判死）"}

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def pair_scan(s, t, w):
    M = s.size
    q = s + t
    pos = np.searchsorted(s, q)
    best = np.inf
    for off in (-2, -1, 0, 1, 2):
        p = np.clip(pos + off, 0, M - 1)
        d = s[p] - q
        dev = np.abs(np.expm1(d))
        same = (p == np.arange(M))
        dev = np.where(same, np.inf, dev)
        best = min(best, float(dev.min()))
    dpos, dneg = math.log1p(w), math.log1p(-w)
    lo = np.searchsorted(s, q + dneg, "left")
    hi = np.searchsorted(s, q + dpos, "right")
    idx = np.arange(M)
    E = int((hi - lo).sum()) - int(np.count_nonzero((idx >= lo) & (idx < hi)))
    return best, E


def target(h, l):
    return math.log(MASS[h] / MASS[l]), 3 * math.sqrt(SIG[h] ** 2 + SIG[l] ** 2)


def gset(N):
    nmax = N // 2
    return [4 * math.sin(math.pi * n / N) ** 2 for n in range(1, nmax + 1)]


def spec(key, N, K, r):
    lm = [(291.5 - m) * LOGP for m in range(K)]
    g = gset(N)
    if key == "C0":
        logs = [math.log(x) + y for x in g for y in lm]
    elif key == "C2":
        logs = [max(lm[m], lm[m2]) + math.log1p(math.exp(-abs(lm[m] - lm[m2])))
                for m in range(K) for m2 in range(m, K)]
    elif key == "C6":
        if N != 88:
            return None
        P = (1, 2, 3, 4, 5, 7, 9, 11, 13)
        logs = [math.log(g[n - 1]) + y for n in P for y in lm]
    else:
        raise KeyError(key)
    arr = np.array(sorted(logs))
    if r == 0.5:
        arr = 0.5 * arr
    return arr


def cell(key, N, K, r):
    s = spec(key, N, K, r)
    if s is None:
        return None
    rows = []
    for label, h, l in [(f"{a}/{b}", a, b) for a, b in R9]:
        t, w = target(h, l)
        dev, E = pair_scan(s, t, w)
        rows.append({"ratio": label, "dev": dev, "dev_over_3sigma": dev / w, "E": E,
                     "pass": dev <= w, "in_R8": (h, l) in R8})
    return {"N": N, "K": K, "r": r, "M": int(s.size),
            "span": float(math.exp(s[-1] - s[0])),
            "pass8": sum(x["pass"] for x in rows if x["in_R8"]),
            "pass9": sum(x["pass"] for x in rows),
            "rows": rows}


def main():
    print("=" * 100)
    print("M36 scripts/04 — T4 剛性：N × K × r")
    print("=" * 100)
    out = {}
    a02 = json.load(open(os.path.join(DATA, "02_achievability.json"), encoding="utf-8"))["out"]

    for key in ["C0", "C2", "C6"]:
        print(f"\n[{key}]")
        cells = []
        Ns = [88, 90, 176] if key != "C2" else [88]
        for N in Ns:
            for K in (34, 21):
                for r in (1.0, 0.5):
                    c = cell(key, N, K, r)
                    if c is None:
                        print(f"  N={N:>3} K={K} r={r}: 不適用（見 U4）")
                        continue
                    cells.append(c)
                    mu = next(x for x in c["rows"] if x["ratio"] == "mu/e")
                    tm = next(x for x in c["rows"] if x["ratio"] == "tau/mu")
                    print(f"  N={N:>3} K={K} r={r:<4}: M={c['M']:>5} span={c['span']:.3e} "
                          f"R8={c['pass8']}/8 R9={c['pass9']}/9 "
                          f"μ/e={mu['dev_over_3sigma']:8.1f}×3σ τ/μ={tm['dev_over_3sigma']:6.2f}×3σ "
                          f"{'🔴' if not mu['pass'] else '🟡'}")
        out[key] = cells

    # S1
    ref = next(c for c in out["C0"] if c["N"] == 88 and c["K"] == 34 and c["r"] == 1.0)
    ok = True
    for lab, h, l in [(f"{a}/{b}", a, b) for a, b in R8]:
        got = next(x["dev_over_3sigma"] for x in ref["rows"] if x["ratio"] == lab)
        want = next(x["dev_over_3sigma"] for x in a02["C0"]["rows"] if x["ratio"] == lab)
        if abs(got - want) > 1e-9 * max(1, abs(want)):
            ok = False
            print(f"    mismatch {lab}: {got} vs {want}")
    chk("S1", ok, "C0(88,34,r=1) 與 scripts/02 逐比一致")

    g1_90 = 4 * math.sin(math.pi / 90) ** 2
    chk("S2", abs(g1_90 - 0.00487189948035) < 1e-13, f"γ₁(/90) = {g1_90:.15f}")

    # 匯總：8/8 是否存在；只出現在何處
    best = {}
    for key, cells in out.items():
        b = max(cells, key=lambda c: (c["pass8"], c["pass9"]))
        best[key] = {"N": b["N"], "K": b["K"], "r": b["r"], "pass8": b["pass8"], "pass9": b["pass9"],
                     "legal": b["N"] in (88, 90)}
        print(f"\n  {key} 最佳：N={b['N']} K={b['K']} r={b['r']} → {b['pass8']}/8（{b['pass9']}/9）"
              f"｜N 合法性 = {LEGAL[b['N']]}")
    any8 = any(v["pass8"] >= 8 for v in best.values())
    legal8 = any(v["pass8"] >= 8 and v["legal"] for v in best.values())
    chk("U3", not legal8, f"合法 N 內無 8/8；全體（含 176）有 8/8 = {any8}")

    # 8/8 是否只在 176？
    only176 = all((v["N"] == 176 or v["pass8"] < 8) for v in best.values())
    print(f"\n[U3] 8/8 只出現於 176 = {only176}（若真，屬非正典環，不得升格）")

    npass = sum(1 for c in checks if c["pass"])
    print("\n" + "=" * 100)
    print(f"RESULT {npass}/{len(checks)} PASS")
    print("=" * 100)
    json.dump({"script": "04_variants.py", "legal": LEGAL, "cells": out, "best": best,
               "any8": any8, "legal8": legal8, "only176": only176,
               "checks": checks, "n_pass": npass, "n_total": len(checks),
               "verdict": "PASS" if npass == len(checks) else "FAIL"},
              open(os.path.join(DATA, "04_variants.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("[OUT] data/04_variants.json")
    sys.exit(0 if npass == len(checks) else 1)


if __name__ == "__main__":
    main()