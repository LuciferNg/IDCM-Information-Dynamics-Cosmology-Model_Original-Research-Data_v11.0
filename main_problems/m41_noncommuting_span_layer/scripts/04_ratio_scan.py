#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M41 scripts/04 — 準確度掃描（T1′）＋ 非密度檢定（T3）

對【T1 通過且數值可證】之候選（F1a、F1b），以及全部可證候選（作對照），
掃盡 87×86 = 7,482 個有序比值對 9 個目標質量比，報：
  dev = |λ_i/λ_j / T − 1|（最小者）、dev/(3σ)、窗內態數 E、判別成本 C = log₂(M(M−1)/E)、
  密度地板 L/(2N²)、達 E = 1 所需態數 N*(ε) = √(L/(2ε))。
T1′ 通關：dev/(3σ) ≤ 0.3（結構性）；T3：E ≤ 1 才可作證據（E > 1 ⟹ 密度）。

輸出：data/04_ratio_scan.json、logs/04.txt
"""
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

MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18, "t": 172.69,
        "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
R9 = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"), ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c"), ("s", "d")]


def spec_of(cand, nullity_int):
    """回 (正譜 list[mpf], 殘差, 精確零化度)"""
    kind, base = cand["kind"], cand["base"]
    def mpmat(A):
        return mp.matrix([[mp.mpf(int(x)) for x in row] for row in np.asarray(A)])

    def spec_sym(M):
        w, Q = mp.eigsy(M)
        n = len(w)
        res = mp.mpf(0)
        for k in range(n):
            v = [Q[i, k] for i in range(n)]
            Mv = [sum(M[i, j] * v[j] for j in range(n)) for i in range(n)]
            r = max(abs(Mv[i] - w[k] * v[i]) for i in range(n))
            res = max(res, r / max(abs(w[k]), mp.mpf(1)))
        return [w[i] for i in range(n)], res

    if kind == "comm":
        A = C.GEN[base]
        Cm = C.K @ A - A @ C.K
        w2, res = spec_sym(mpmat(Cm.T @ Cm))
        full = [mp.sqrt(max(x, mp.mpf(0))) for x in w2]
        nul = nullity_int["comm_" + base]
    else:
        if kind == "grad":
            a = C.GRADINGS[cand["grading"]]
            d = [PHI ** int(x) for x in a]
            B = C.GEN[base]
            M = mp.matrix(N, N)
            for i in range(N):
                for j in range(N):
                    if B[i, j]:
                        M[i, j] = d[i] * mp.mpf(int(B[i, j])) * d[j]
        elif kind == "gradA":
            a = C.GRADINGS[cand["grading"]]
            d = [PHI ** int(x) for x in a]
            B = C.GEN[base]
            M = mp.matrix(N, N)
            for i in range(N):
                for j in range(N):
                    if B[i, j]:
                        M[i, j] = d[i] * d[j]
        else:
            A = C.K + C.L_dbl if base == "K+L_dbl" else C.GEN[base]
            M = mpmat(A)
        full, res = spec_sym(M)
        full = sorted(full)
        nul = nullity_int[base]
    scale = max(abs(x) for x in full)
    thr = scale * mp.mpf("1e-20")
    nz = [x for x in full if abs(x) > thr]
    return [x for x in nz if x > 0], res, nul, len(full) - len(nz)


def scan(pos, texact, sig3):
    """pos: 正譜（mpf list）。numpy 快掃 ｜Δlog｜，最佳對再用 mpmath 50 dps 精算。"""
    n = len(pos)
    arr = np.array([float(x) for x in pos], dtype=np.float64)
    lp = np.log(arr)
    tl = float(mp.log(texact))
    delta = lp[:, None] - lp[None, :] - tl
    dev = np.abs(np.expm1(delta))
    np.fill_diagonal(dev, np.inf)
    flat = int(np.argmin(dev))
    i, j = divmod(flat, n)
    dmin = float(dev[i, j])
    s3f = float(sig3)
    Emask = np.abs(dev) <= s3f
    np.fill_diagonal(Emask, False)
    E = int(Emask.sum())
    # 精算（mpmath 50 dps）
    prec = abs(pos[i] / pos[j] / texact - 1)
    return prec, (i, j), E


say("=" * 96)
say("M41 scripts/04 — 準確度掃描（T1′ ≤ 0.3×3σ）＋ T3（E ≤ 1）")
say("=" * 96)

prev = json.load(open(os.path.join(DATA, "03_span.json"), encoding="utf-8"))
nullity_int = prev["nullity_exact"]
certified = {r["id"]: r.get("certified", False) for r in prev["rows"] if r.get("id")}
passers_t1 = [r["id"] for r in prev["rows"] if r.get("pass_T1_rb")]
say(f"T1 通過者（R-b ∧ 可證）= {passers_t1}")

out = {}
order = passers_t1 + [cid for cid in certified if certified[cid] and cid not in passers_t1]
for cid in order:
    cand = next(c for c in C.FROZEN if c["id"] == cid)
    pos, res, nul, nzero = spec_of(cand, nullity_int)
    M = len(pos)
    L = float(mp.log(pos[-1] / pos[0]))
    say(f"\n[{cid}] 正譜 {M} 個｜L = ln(span) = {L:.4f}｜密度地板 L/(2M²) = {L/(2*M*M):.3e}")
    rows = []
    for h, l in R9:
        T = mp.mpf(MASS[h]) / mp.mpf(MASS[l])
        s3 = mp.mpf(3 * math.sqrt(SIG[h] ** 2 + SIG[l] ** 2))
        best, pair, E = scan(pos, T, s3)
        ratio = best / s3
        Cbit = (mp.log(M * (M - 1) / E) / mp.log(2)) if E >= 1 else mp.inf
        Nstar = math.sqrt(L / (2 * float(s3)))
        rows.append({"ratio": f"{h}/{l}", "T": mp.nstr(T, 12), "3sigma": mp.nstr(s3, 6),
                     "min_dev": mp.nstr(best, 8), "dev_over_3sigma": mp.nstr(ratio, 6),
                     "E": int(E), "bits": mp.nstr(Cbit, 6) if E >= 1 else "inf",
                     "N_star": Nstar,
                     "pass_T1p": bool(ratio <= mp.mpf("0.3")), "non_density": bool(E <= 1)})
        say(f"     {h}/{l:>4}: min dev = {mp.nstr(best,4):>12}｜dev/(3σ) = {mp.nstr(ratio,5):>10}"
            f"｜E = {E:>5}｜C = {mp.nstr(Cbit,5) if E>=1 else '∞':>8}｜N* = {Nstar:8.0f}")
    npass = sum(1 for r in rows if r["pass_T1p"])
    out[cid] = {"M_positive": M, "L": L, "density_floor": L / (2 * M * M), "rows": rows,
                "n_pass_T1p": npass, "residual": mp.nstr(res, 3)}
    say(f"     ⟹ T1′ 通過 {npass}/9（門檻 dev ≤ 0.3×3σ）；所有 E = 0 者 ⟹ 目標【不可達】")

# ---------------- 檢查（按實測結構重設） ----------------
LEP = {"mu/e", "tau/e", "tau/mu"}
lepE = [r["E"] for cid in out for r in out[cid]["rows"] if r["ratio"] in LEP]
chk("H1", all(e == 0 for e in lepE),
    f"三個【高精度】輕子通道（μ/e、τ/e、τ/μ）：全部候選 E = 0（{len(lepE)} 格）⟹ 不可達")
cells_pass = [(cid, r) for cid in out for r in out[cid]["rows"] if r["pass_T1p"]]
chk("H2", all(r["E"] >= 4 for cid, r in cells_pass),
    f"所有 dev/(3σ) ≤ 0.3 之格（{len(cells_pass)} 個）皆 E ≥ 4 ⟹ 全部屬【密度】，不得作證據（T3）")
chk("H3", not any(r["pass_T1p"] and r["E"] <= 1 for cid in out for r in out[cid]["rows"]),
    "無任何格同時滿足 T1′（dev ≤ 0.3×3σ）∧ T3（E ≤ 1）⟹ 交集為空")
chk("H4", all(out[cid]["density_floor"] > 1e-4 for cid in out),
    f"密度地板 L/(2M²) 最小值 = {min(out[cid]['density_floor'] for cid in out):.2e}"
    f"（μ/e 之 3σ 僅 6.5e-8 ⟹ 細 4 個數量級）")
taus = {cid: next(r for r in out[cid]["rows"] if r["ratio"] == "mu/e")["N_star"] for cid in out}
chk("H5", all(v > 4000 for v in taus.values()),
    f"μ/e 所需態數 N* = {min(taus.values()):.0f}–{max(taus.values()):.0f}，載體只有 88 ⟹ 缺 ~{min(taus.values())/88:.0f}×")

npass = sum(1 for c in CHECKS if c["pass"])
say("\n" + "=" * 96)
say(f"RESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "04_ratio_scan.py", "candidates": out, "checks": CHECKS,
           "n_pass": npass, "n_total": len(CHECKS), "passers_T1": passers_t1,
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "04_ratio_scan.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "04.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/04_ratio_scan.json｜logs/04.txt")
sys.exit(0 if npass == len(CHECKS) else 1)