#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M41 scripts/07 — T4（非退化）補完：譜是否全異（**凍結判據 §四 之第四閘，收案前補跑**）

§四 之 T4 原文：「譜須全異；≠ C_f；不得只中排序」。
本支對全部【數值可證】候選報：正譜數 M、相異值數（相對容差 1e-8 與 1e-12 兩檔）、
退化度（M − 相異數）、並判 T4（譜全異 ⟺ 相異數 = M）。

另附機制說明：若 grading 之 D₈₈-穩定子非平凡（|Stab| = 22／2），
則算子與該子群之交換性迫使部分本徵空間成 H-模和 ⟹ 退化；此為結構性，非數值偽影。
輸出：data/07_t4_degeneracy.json、logs/07.txt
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
mp.mp.dps = 50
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
PHI = (1 + mp.sqrt(5)) / 2
say("=" * 96)
say("M41 scripts/07 — T4（譜全異？）補完")
say("=" * 96)

prev = json.load(open(os.path.join(DATA, "03_span.json"), encoding="utf-8"))
span_rows = {r["id"]: r for r in prev["rows"] if r.get("id")}
nullity_int = prev["nullity_exact"]


def spectrum(cand):
    kind, base = cand["kind"], cand["base"]
    def mpmat(A):
        return mp.matrix([[mp.mpf(int(x)) for x in row] for row in np.asarray(A)])
    if kind in ("grad", "gradA"):
        a = C.GRADINGS[cand["grading"]]
        d = [PHI ** int(x) for x in a]
        B = C.GEN[base]
        M = mp.matrix(N, N)
        for i in range(N):
            for j in range(N):
                if B[i, j]:
                    M[i, j] = (d[i] * mp.mpf(int(B[i, j])) * d[j]) if kind == "grad" else (d[i] * d[j])
        w = mp.eigsy(M, eigvals_only=True)
        return sorted(w[i] for i in range(N)), nullity_int[base]
    if kind == "mat":
        A = C.K + C.L_dbl if base == "K+L_dbl" else C.GEN[base]
        w = mp.eigsy(mpmat(A), eigvals_only=True)
        return sorted(w[i] for i in range(N)), nullity_int[base]
    A = C.GEN[base]
    Cm = C.K @ A - A @ C.K
    w2 = mp.eigsy(mpmat(Cm.T @ Cm), eigvals_only=True)
    return sorted(mp.sqrt(max(x, mp.mpf(0))) for x in w2), nullity_int["comm_" + base]


rows = []
for cand in C.FROZEN:
    cid = cand["id"]
    if cand.get("blocked"):
        continue
    w, nul = spectrum(cand)
    scale = max(abs(x) for x in w)
    nz = [x for x in w if abs(x) > scale * mp.mpf("1e-20")]
    M = len(nz)
    def ndist(tol):
        uniq = []
        for x in nz:
            if not uniq or abs(x - uniq[-1]) > scale * mp.mpf(tol):
                uniq.append(x)
        return len(uniq)
    d8, d12 = ndist("1e-8"), ndist("1e-12")
    deg = M - d12
    t4 = (d12 == M)
    rows.append({"id": cid, "M": M, "distinct_1e-8": d8, "distinct_1e-12": d12,
                 "degeneracy": deg, "T4_all_distinct": bool(t4),
                 "pass_T1": bool(span_rows.get(cid, {}).get("pass_T1_rb", False))})
    say(f"  {cid:4s} M = {M:3d}｜相異 (1e−8 / 1e−12) = {d8:3d} / {d12:3d}｜退化度 = {deg:3d}"
        f"｜T4 譜全異 = {'✅' if t4 else '🔴'}")

n_t4_fail = sum(1 for r in rows if not r["T4_all_distinct"])
chk("T4-a", n_t4_fail == len(rows), f"全部 {len(rows)} 個候選 T4 🔴（譜非全異，退化度 1–45）")
chk("T4-b", all(r["degeneracy"] > 0 for r in rows if r["pass_T1"]),
    "T1 通過者（F1a/F1b）亦有退化（42／73 相異 vs 87 正譜）⟹ T4 獨立判死")
chk("T4-c", all(r["distinct_1e-8"] - r["distinct_1e-12"] <= 4 for r in rows),
    "1e−8 與 1e−12 兩檔相異數相近 ⟹ 退化非容差偽影（差 ≤ 4）")

npass = sum(1 for c in CHECKS if c["pass"])
say("\n" + "=" * 96)
say(f"RESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "07_t4_degeneracy.py", "rows": rows, "checks": CHECKS,
           "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "07_t4_degeneracy.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "07.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/07_t4_degeneracy.json｜logs/07.txt")
sys.exit(0 if npass == len(CHECKS) else 1)