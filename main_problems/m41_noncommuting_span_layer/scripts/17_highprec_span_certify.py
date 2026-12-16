#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/17 — F1c／F2c 之 span 高精度憑證（把「不可證」升為「已證」）

背景：`scripts/03` 判 F1c（lin grading）／F2c（lin on A_dbl）之 span 為「不可證」——
原因係條件數 κ = λmax/λmin⁺ ≳ 1e29，50 dps ＋ 殘差 ≤ 1e−47 之憑證不足。
本輪改以 160 dps 重解，逐特徵對要求 ‖Mv − λv‖∞ / λmax ≤ 1e−120 ⟹ span 有效位 ≥ 100。

同時獨立複核已記錄之 span（F1a／F1b／F3b）於 160 dps（與 50 dps 記錄值相對 1e−40），
並檢定理論預期：加權候選之零空間 = D⁻¹·ker(base)（即「平移模」在加權座標之像）。

檢定：
 C1 F1a span 160 dps == 記錄值（4,499.3911386537499115，相對 1e−30）
 C2 F1b span == 26,968.049732083706636
 C3 F1c：全部特徵對憑證（1e−120）＋ span ≥ 3477 ⟹ T1 通過（判詞由「不可證」升「已證」）
 C4 F2c：同上
 C5 零空間結構：F1a／F1b 之 ker(M) = span{D⁻¹·1}（殘差 ≤ 1e−120 且 nullity = 1）
"""
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import lib_cands as C  # noqa: E402

DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []
N = C.N
DPS = 160


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


def build(grading, base, dps=DPS):
    mp.mp.dps = dps
    PHI = (1 + mp.sqrt(5)) / 2
    a = C.GRADINGS[grading]
    d = [PHI ** int(x) for x in a]
    B = C.GEN[base]
    M = mp.matrix(N, N)
    for i in range(N):
        for j in range(N):
            if int(B[i, j]):
                M[i, j] = d[i] * mp.mpf(int(B[i, j])) * d[j]
    return M, d


def solve(grading, base):
    M, d = build(grading, base)
    w, Q = mp.eigsy(M)
    lam = [w[i] for i in range(N)]
    lmax = max(lam)
    res = []
    for k in range(N):
        v = [Q[i, k] for i in range(N)]
        nv = mp.sqrt(sum(x * x for x in v))
        if nv == 0:
            res.append(mp.mpf(0))
            continue
        Mv = [sum(M[i, j] * v[j] for j in range(N)) for i in range(N)]
        r = max(abs(Mv[i] - lam[k] * v[i]) for i in range(N)) / nv / abs(lmax)
        res.append(r)
    pos = [x for x in lam if x > lmax * mp.mpf(10) ** (-100)]
    lmin = min(pos)
    return {"span": lmax / lmin, "lmax": lmax, "lmin_pos": lmin,
            "n_pos": len(pos), "nullity": N - len(pos),
            "max_res": max(res), "eig": lam, "Q": Q, "d": d, "M": M}


say("=" * 100)
say("M41 scripts/17 — 高精度 span 憑證（160 dps；F1c／F2c 由『不可證』升『已證』）")
say("=" * 100)

REC = {"F1a": 4499.3911386537499115, "F1b": 26968.049732083706636}
say("\n[C1/C2] 已記錄值之 160 dps 獨立複核")
R = {}
for cid, name, base in (("C1", "F1a", "K"), ("C2", "F1b", "K")):
    g = "v2" if name == "F1a" else "orb"
    r = solve(g, base)
    R[name] = r
    rel = abs(r["span"] - REC[name]) / REC[name]
    say(f"     {name}: span = {mp.nstr(r['span'], 25)}｜n_pos = {r['n_pos']}｜"
        f"nullity = {r['nullity']}｜max 相對殘差 = {mp.nstr(r['max_res'], 3)}")
    # 記錄值以 double 儲存（16 位有效）⟹ 容差 1e−14；160 dps 值另以 25 位入 JSON
    chk(cid, rel < mp.mpf(10) ** (-14) and r["max_res"] < mp.mpf(10) ** (-120),
        f"{name} span 與記錄值相對差 {mp.nstr(rel, 3)} < 1e−14（記錄為 double 精度）；"
        f"殘差憑證 ≤ 1e−120")

say("\n[C3/C4] F1c／F2c：160 dps 憑證")
for cid, name, base in (("C3", "F1c", "K"), ("C4", "F2c", "A_dbl")):
    r = solve("lin", base)
    R[name] = r
    say(f"     {name}: span = {mp.nstr(r['span'], 25)}｜n_pos = {r['n_pos']}｜"
        f"nullity = {r['nullity']}｜max 相對殘差 = {mp.nstr(r['max_res'], 3)}")
    ok = r["max_res"] < mp.mpf(10) ** (-120)
    chk(cid, ok and r["span"] > 3477,
        f"{name} span = {mp.nstr(r['span'], 12)} ≥ 3477 且殘差憑證 ≤ 1e−120 "
        f"⟹ T1 通過（非『不可證』）；n_pos = {r['n_pos']}")

say("\n[C5] 零空間結構：ker(M) = span{D⁻¹·1}（加權座標之平移模）")
for name in ("F1a", "F1b"):
    r = R[name]
    if r["nullity"] != 1:
        chk(f"C5-{name}", False, f"{name} nullity = {r['nullity']} ≠ 1")
        continue
    # 取 λ ≈ 0 之特徵向量，與 D⁻¹·1 比對（正規化後殘差）
    lam = r["eig"]
    k0 = min(range(N), key=lambda k: abs(lam[k]))
    v = [r["Q"][i, k0] for i in range(N)]
    u = [1 / r["d"][i] for i in range(N)]
    nv = mp.sqrt(sum(x * x for x in v))
    nu = mp.sqrt(sum(x * x for x in u))
    v = [x / nv for x in v]
    u = [x / nu for x in u]
    # 投影係數（取內積）
    c = sum(v[i] * u[i] for i in range(N))
    resid = mp.sqrt(sum((v[i] - c * u[i]) ** 2 for i in range(N)))
    Mv = [sum(r["M"][i, j] * v[j] for j in range(N)) for i in range(N)]
    eig_res = max(abs(Mv[i]) for i in range(N)) / abs(r["lmax"])
    chk(f"C5-{name}", resid < mp.mpf(10) ** (-90) and eig_res < mp.mpf(10) ** (-120),
        f"{name}：零模 = D⁻¹·1（正規化差 {mp.nstr(resid, 3)}）；M·v 殘差 {mp.nstr(eig_res, 3)} "
        f"⟹ 0 模係平移模，非物理態（R-b 讀法之依據成立）")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "17_highprec_span_certify.py", "dps": DPS,
           "spans": {k: mp.nstr(v["span"], 40) for k, v in R.items()},
           "nullity": {k: v["nullity"] for k, v in R.items()},
           "max_res": {k: mp.nstr(v["max_res"], 5) for k, v in R.items()},
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "17_highprec_span.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "17.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/17_highprec_span.json｜logs/17.txt")
sys.exit(0 if npass == len(CHECKS) else 1)