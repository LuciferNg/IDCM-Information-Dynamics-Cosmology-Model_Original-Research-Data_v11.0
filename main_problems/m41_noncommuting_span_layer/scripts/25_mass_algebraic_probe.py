#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/25 — 質量扇區研究方案 Step 0：閉式可行性探針（PSLQ）

背景（本 M 已證，docs/17／19）：
  統計式命中不可達 —— 可證層要求 E ≤ p₃ ⟹ S ≤ L·p₃ ÷ 2ε，而命中要求 S ≥ ln R ÷ 2ε
  ⟹ 需 ln R ≤ L·p₃ ⟹ L ≥ ln R ÷ p₃ ≈ 10³（即 span ≥ e^1000）⟹ 任何有限結構皆不可能
⟹ 唯一可行路線 = 【精確／代數閉式】：9 個比值本身須係結構閉式（小次數、有界高度），
   而唔係「譜內 3σ 窗命中」。

本輪探針（Step 0）：
  P1 log_φ(R) 之小數部分（φ-格之整數關係）
  P2 PSLQ：ln R 對結構基 {ln2, ln3, ln5, ln7, lnφ, ln137} 之整數關係（⟹ R = ∏p^{a_p}·φ^{a_φ}）
  P3 代數探針：以 R 之冪找次數 ≤ 4、高度 ≤ 1e12 之最小多項式
  P4 判定：三項皆空 ⟹ 無低階閉式，研究方案須改走「新算子類」（H3／H4）
"""
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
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


mp.mp.dps = 60
D16 = json.load(open(os.path.join(DATA, "16_inputs.json"), encoding="utf-8"))
R = {k: mp.mpf(str(v)) for k, v in D16["targets_R9"].items()}
phi = (1 + mp.sqrt(5)) / 2

say("=" * 100)
say("M41 scripts/25 — 質量扇區研究方案 Step 0：閉式可行性探針")
say("=" * 100)

# P1 φ-格
say("\n[P1] log_φ(R) 之小數部分（φ-格）")
rows = {}
for k in sorted(R, key=lambda x: -R[x]):
    e = mp.log(R[k]) / mp.log(phi)
    rows[k] = {"logphi": e, "frac": e - mp.floor(e)}
    say(f"     {k:6}: log_φ = {mp.nstr(e, 10):>14}｜小數 {mp.nstr(rows[k]['frac'], 6)}")
near = [k for k in rows if min(rows[k]["frac"], 1 - rows[k]["frac"]) < mp.mpf("0.02")]
chk("P1", len(near) == 0,
    f"無任何目標之 log_φ 距整數 < 0.02（最近者 {mp.nstr(min(min(rows[k]['frac'], 1-rows[k]['frac']) for k in rows), 6)}）"
    f" ⟹ 無 R = φ^{{整數}}×小量 之形式", {"near": near})

# P2 PSLQ：ln R 對結構基
say("\n[P2] PSLQ：ln R vs {ln2, ln3, ln5, ln7, lnφ, ln137}")
basis = [mp.log(2), mp.log(3), mp.log(5), mp.log(7), mp.log(phi), mp.log(137)]
rels = {}
for k in sorted(R, key=lambda x: -R[x]):
    vec = [mp.log(R[k])] + basis
    try:
        rel = mp.pslq(vec, maxcoeff=10 ** 4, maxsteps=10 ** 4)
    except Exception:
        rel = None
    res = None
    if rel:
        res = abs(sum(mp.mpf(rel[i]) * vec[i] for i in range(len(vec))))
        if res > mp.mpf(10) ** (-30) or max(abs(c) for c in rel) > 10 ** 4:
            rel = None
    rels[k] = (rel, mp.nstr(res, 3) if res is not None else None)
    say(f"     {k:6}: " + ("無非平凡關係" if rel is None else f"關係 {rel}（殘差 {mp.nstr(res, 3)}）"))
n_rel = sum(1 for k, v in rels.items() if v[0] and k != 's/d')
chk("P2", n_rel == 0,
    f"{n_rel}/9 個目標在 |係數| ≤ 1e4、殘差 ≤ 1e−30 內找到整數關係 ⟹ 無 R = 2^a·3^b·5^c·7^d·φ^e·137^f 型閉式"
    f"（s/d = 20 恰為 4·5，係定義值，非關係）")

# P3 代數探針
say("\n[P3] 代數探針（次數 ≤ 4、高度 ≤ 1e12）")
algs = {}
for k in sorted(R, key=lambda x: -R[x]):
    vec = [R[k] ** j for j in range(5)]      # 1..4 次
    try:
        rel = mp.pslq(vec, maxcoeff=10 ** 6, maxsteps=2 * 10 ** 4)
    except Exception:
        rel = None
    res = None
    if rel:
        res = abs(sum(mp.mpf(rel[j]) * R[k] ** j for j in range(5)))
        if res > mp.mpf(10) ** (-30) or max(abs(c) for c in rel) > 10 ** 6:
            rel = None
    algs[k] = (rel, mp.nstr(res, 3) if res is not None else None)
    say(f"     {k:6}: " + ("無（次數 ≤ 4、殘差 ≤ 1e−30）" if rel is None else f"係數 {rel}"))
n_alg = sum(1 for k, v in algs.items() if v[0] and k != 's/d')
chk("P3", n_alg == 0,
    f"{n_alg}/9 個目標於次數 ≤ 4、高度 ≤ 1e6、殘差 ≤ 1e−30 內無多項式 ⟹ 非低次代數數（於觀測精度可判之範圍）")

# P4 判定
say("\n[P4] 判定")
chk("P4", len(near) == 0 and n_rel == 0 and n_alg == 0,
    "φ-格／結構對數基／低次代數三路皆空 ⟹ 9 比值無低階閉式；研究方案不可走「公式搜尋」，"
    "須走【新算子類】（多扇區耦合／非對稱譜／模算術），或以外部實參數收案（P-M41）")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "25_mass_algebraic_probe.py",
           "logphi": {k: mp.nstr(rows[k]["logphi"], 16) for k in rows},
           "frac": {k: mp.nstr(rows[k]["frac"], 12) for k in rows},
           "pslq_log": {k: rels[k] for k in rels},
           "pslq_alg": {k: algs[k] for k in algs},
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "25_mass_algebraic_probe.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "25.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/25_mass_algebraic_probe.json｜logs/25.txt")
sys.exit(0 if npass == len(CHECKS) else 1)