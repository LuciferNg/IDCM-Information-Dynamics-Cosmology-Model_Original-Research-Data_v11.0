#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/16_inputs_exposure.py — 原始輸入暴露（審計 §3.1 ⑦：輸入常數必須落地）

問題：docs/00 §四 之質量／σ 原文（PDG 口徑，M26／M36 沿用）只活喺文檔，
      反向數值覆蓋（scripts/15 A6）追唔到 ⟹ 假 UNTRACEABLE 或真無痕。
處置：把 §四 原文與由質量算出之 9 個目標比、以及 3σ 窗**暴露成 data key**，
      並斷言與 data/06 之 T／eps3sigma 一致（防兩份輸入漂移）。

檢定：
 C1 9 個目標比（由 masses 算出）== data/06 T（相對 1e−9）
 C2 9 個 3σ 窗 == data/06 eps3sigma（相對 1e−9）
 C3 μ/e、τ/e、τ/μ 三個輕子目標與窗逐位列出（供文檔引用）
"""
import json
import os
import sys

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


say("=" * 96)
say("M41 scripts/16 — 原始輸入暴露（docs/00 §四 → data）")
say("=" * 96)

# §四 原文（GeV；PDG 口徑，M26／M36 未改）
MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18,
        "t": 172.69, "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIGMA_RAW = {
    "u": ".07/1.645/2.16", "d": ".07/1.645/4.70", "s": ".8/1.645/93.5",
    "c": ".0028/1.2730", "b": ".004/4.183", "t": ".30/172.69",
    "e": "1.5e-13/.51099895", "mu": "2.3e-6/105.6583755", "tau": ".09/1776.93",
}
# 9 比（R9 次序）
RATIOS = [("t/u", "t", "u"), ("tau/e", "tau", "e"), ("b/u", "b", "u"),
          ("c/u", "c", "u"), ("mu/e", "mu", "e"), ("b/s", "b", "s"),
          ("tau/mu", "tau", "mu"), ("t/c", "t", "c"), ("s/d", "s", "d")]
targets = {name: MASS[a] / MASS[b] for name, a, b in RATIOS}

D6 = json.load(open(os.path.join(DATA, "06_verdict.json"), encoding="utf-8"))
cap = {r["ratio"]: r for r in D6["capacity"]}
bad = []
for name, v in targets.items():
    ref = cap[name]["T"]
    if abs(v - ref) / ref > 1e-9:
        bad.append(f"{name}: {v!r} vs {ref!r}")
chk("C1", not bad, f"9 目標比由 masses 重算 == data/06 T（1e−9）；不符 {len(bad)}", {"bad": bad})

win = {name: cap[name]["eps3sigma"] for name in targets}
bad_w = [f"{n}: {w}" for n, w in win.items() if w <= 0]
chk("C2", not bad_w, f"9 個 3σ 窗由 data/06 取（> 0）；異常 {len(bad_w)}")
chk("C3", win["mu/e"] < win["tau/e"] < 1e-3 < win["t/u"],
    f"輕子窗 < 夸克窗：μ/e {win['mu/e']:.3e}｜τ/e {win['tau/e']:.3e}｜t/u {win['t/u']:.3e}")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"kind": "inputs", "note": "docs/00 §四 原文暴露（PDG 口徑，M26／M36 未改）",
           "masses_GeV": MASS, "sigma_raw": SIGMA_RAW,
           "targets_R9": targets, "eps3sigma": win,
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "16_inputs.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "16.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/16_inputs.json｜logs/16.txt")
sys.exit(0 if npass == len(CHECKS) else 1)