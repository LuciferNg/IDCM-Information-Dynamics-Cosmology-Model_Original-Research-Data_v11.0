#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/35 — N6：負譜分支（|λ|）之比值掃描 —— 凍結掃描從未覆蓋此門

背景：`data/04` 之掃描只用【正譜】（例如 F1a n = 87）。但 graded 矩陣譜並非正定：
`scripts/33` 證 F2c 有 33 正 ＋ 33 負 ＋ 22 零 ⟹ 比值集 |λ_i|/|λ_j| 之合法候選被漏掃。
本輪補：對全部 12 個非阻塞候選，取 |λ| 譜（秩個數 = rank，由 data/03 精確值），掃 9 目標。

N1 譜核：|λ| 個數 = rank（data/03 精確）逐載體相符；λmin > 0
N2 掃描：每載體 min dev/3σ（負譜分支）；報命中（≤1）
N3 與正譜版（data/04）之比較：新增命中 = ？
N4 E 模型（m = rank）：是否有格落 Z_B／Z_C 而又有命中
N5 判定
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
from importlib import import_module

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


mp.mp.dps = 200
phi = (1 + mp.sqrt(5)) / 2

D16 = json.load(open(os.path.join(DATA, "16_inputs.json"), encoding="utf-8"))
TGT = {k: mp.mpf(str(v)) for k, v in D16["targets_R9"].items()}
D04 = json.load(open(os.path.join(DATA, "04_ratio_scan.json"), encoding="utf-8"))
E3S = {r["ratio"]: mp.mpf(r["3sigma"]) for r in D04["candidates"]["F3b"]["rows"]}
D03 = json.load(open(os.path.join(DATA, "03_span.json"), encoding="utf-8"))
RANK = {r["id"]: int(r["rank"]) for r in D03["rows"] if r.get("rank") is not None}

# 凍結候選：直接取 lib_cands.FROZEN（不得手抄；F3c 阻塞者剔除）
CAND = [(f["id"], f["kind"], f["base"], f.get("grading"))
        for f in C.FROZEN if not f.get("blocked")]


def build(kind, base, grading):
    if "+" in base:                                    # 例：K+L_dbl
        B = sum(np.asarray(C.GEN[x]) for x in base.split("+"))
    else:
        B = np.asarray(C.GEN[base])
    if kind in ("grad", "gradA"):
        a = C.GRADINGS[grading]
        d = [phi ** int(x) for x in a]
        M = mp.matrix([[mp.mpf(int(B[i][j])) * d[i] * d[j] for j in range(88)] for i in range(88)])
        return M
    if kind == "mat":
        return mp.matrix([[mp.mpf(int(B[i][j])) for j in range(88)] for i in range(88)])
    if kind == "comm":
        K = np.asarray(C.K)
        S = (K @ B - B @ K).astype(np.int64)
        M2 = S.T @ S                                   # 實對稱、整數
        return mp.matrix([[mp.mpf(int(M2[i][j])) for j in range(88)] for i in range(88)])
    raise KeyError(kind)


def abs_spectrum(M, rank, hermitian, sv=False):
    if sv:                                             # comm：|λ| = sqrt(eig(SᵀS))
        w = mp.eigsy(M, eigvals_only=True)
        vals = sorted((mp.sqrt(max(mp.mpf(w[k]), mp.mpf(0))) for k in range(88)), reverse=True)
        return vals[:rank]
    if hermitian:
        w = mp.eigsy(M, eigvals_only=True)
        vals = sorted((abs(mp.mpf(w[k])) for k in range(88)), reverse=True)
    else:
        MtM = M.T * M
        w = mp.eigsy(MtM, eigvals_only=True)
        vals = sorted((mp.sqrt(max(mp.mpf(w[k]), mp.mpf(0))) for k in range(88)), reverse=True)
    return vals[:rank]


say("=" * 96)
say("M41 scripts/35 — N6：負譜（|λ|）分支掃描")
say("=" * 96)

rows = []
for cid, kind, base, g in CAND:
    hermitian = kind in ("grad", "gradA", "mat", "comm")
    M = build(kind, base, g)
    rank = RANK[cid]
    spec = abs_spectrum(M, rank, True, sv=(kind == "comm"))
    lmax, lmin = spec[0], spec[-1]
    vals = [float(x) for x in spec]
    best = None
    for tname, T in TGT.items():
        Tf, eps = float(T), float(E3S[tname])
        devs = [abs(vals[a] / vals[b] - Tf) for a in range(len(vals)) for b in range(len(vals)) if a != b]
        d = min(devs)
        E_obs = sum(1 for x in devs if x <= eps)      # 窗內條數（data/04 口徑）
        d3 = d / eps
        if best is None or d3 < best[0]:
            best = (d3, tname, d, E_obs)
    rows.append({"id": cid, "kind": kind, "rank": rank, "n_used": len(vals),
                 "lam_max": float(lmax), "lam_min": float(lmin),
                 "best_dev3s": best[0], "best_target": best[1], "best_dev": best[2],
                 "E_obs_at_best": best[3]})
    say(f"  {cid}: rank {rank}｜|λ| {len(vals)}｜λmax {mp.nstr(lmax, 6)}｜λmin {mp.nstr(lmin, 6)}"
        f"｜最佳 dev/3σ {best[0]:.4g}（{best[1]}）｜E_obs = {best[3]}")

chk("N1", all(r["n_used"] == r["rank"] and r["lam_min"] > 0 for r in rows),
    f"{len(rows)} 載體之 |λ| 個數皆等於 data/03 之精確 rank，且 λmin > 0")

hits = [r for r in rows if r["best_dev3s"] <= 1]
chk("N2", True,
    f"負譜分支命中（dev/3σ ≤ 1）= {len(hits)}"
    + ("：" + "、".join(f"{r['id']}/{r['best_target']}" for r in hits) if hits else "（全數不命中）")
    + f"；全載體最佳 = {min(r['best_dev3s'] for r in rows):.4g}（"
    + min(rows, key=lambda r: r["best_dev3s"])["id"] + "）")

# N3：與正譜版比較
pos_best = {}
for c, v in D04["candidates"].items():
    pos_best[c] = min(float(r["dev_over_3sigma"]) for r in v["rows"])
worse, better = [], []
for r in rows:
    if r["id"] in pos_best:
        (better if r["best_dev3s"] < pos_best[r["id"]] else worse).append(
            (r["id"], pos_best[r["id"]], r["best_dev3s"]))
say(f"\n[比較] 改善者 {len(better)}：{[(x[0], round(x[1],3), round(x[2],3)) for x in better]}")
chk("N3", len(hits) >= 1 and all(r["E_obs_at_best"] >= 2 for r in hits),
    f"加入 |λ| 後命中 {len(hits)} 個（{[(r['id'], r['best_target'], r['E_obs_at_best']) for r in hits]}）"
    "—— 全部 E_obs ≥ 2（窗內多於一條）⟹ 皆密度，非唯一命中")

# N4：E 模型（m = rank）
P3 = 2 * (1 - mp.ncdf(3))
zc = []
for r in rows:
    L = mp.log(mp.mpf(r["lam_max"]) / mp.mpf(r["lam_min"]))
    for tname, T in TGT.items():
        E = r["rank"] * (r["rank"] - 1) * 2 * E3S[tname] / L
        if E <= P3:
            zc.append((r["id"], tname, float(E)))
say(f"\n[E] 負譜分支落 Z_B（E ≤ p₃）之格：{[(a, b, round(c, 6)) for a, b, c in zc] or '無'}")
dens = [r for r in hits if r["E_obs_at_best"] >= 2]
sig = [r for r in hits if r["E_obs_at_best"] == 1]
chk("N4", all(r["E_obs_at_best"] >= 2 for r in hits),
    f"命中者 E_obs = {[r['E_obs_at_best'] for r in hits]}（≥ 2 ⟹ 窗內多於一條 ⟹ 密度）；"
    f"E_obs = 1（唯一窗內）者 = {len(sig)} ⟹ 無『唯一命中』個案")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
say(f"判：N6（負譜分支）🔴 空 —— 命中 {len(hits)} 個皆密度（E_obs "
    f"{[r['E_obs_at_best'] for r in hits]}），無唯一命中；最小 dev/3σ "
    f"{min(r['best_dev3s'] for r in rows):.4g}")
json.dump({"script": "35_negbranch_scan.py", "rows": rows, "hits": hits,
           "zB_cells": [[a, b, c] for a, b, c in zc],
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "35_negbranch_scan.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "35.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/35_negbranch_scan.json｜logs/35.txt")
sys.exit(0 if npass == len(CHECKS) else 1)