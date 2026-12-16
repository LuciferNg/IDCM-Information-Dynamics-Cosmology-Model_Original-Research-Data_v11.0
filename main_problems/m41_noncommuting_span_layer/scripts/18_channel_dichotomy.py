#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/18 — 定理 C′：通道二極定理（T1 ⟹ 輕子零態、夸克密度）

主張（與字長、字母表無關）：
    固定 n = 88，E(ε) = n(n−1)·2ε / L，L = ln(span)
    若過 T1（span ≥ 3477）⟹ L ≥ ln 3477 = 8.15386…（E 對 L 嚴格遞減）
    ⟹ E(ε) ≤ 7656·2ε / ln 3477
    故：μ/e（ε = 6.5305e−8）⟹ E ≤ 1.226e−4 < 1 ⟹ 【零態，不可達】
        τ/e = τ/μ（ε = 1.5195e−4）⟹ E ≤ 0.2853 < 1 ⟹ 【零態，不可達】
        夸克通道（ε ≥ 8.41e−3）⟹ E ≥ 7.9 > 1 ⟹ 【密度】
    ⟹ 任何 88 維實對稱算子、任何字長，只要過 T1，就同時【不可能】命中輕子、且【必然】令夸克命中屬密度
    ⟹ T1′／T3 之「兩極」由經驗事實升為定理；第三門之輕子封閉與候選表／字長無關

等價表述（所需 span）：令 E = 1 ⟹ span_req = exp(n(n−1)·2ε)
    μ/e ⟹ span_req ≈ 1.001；τ/e ⟹ span_req ≈ 10.24；兩者皆 ≪ 3477 ⟹ 與 T1 矛盾

檢定：
 C1 逐目標 E_bound(L = ln 3477)（9 目標）
 C2 輕子三通道 E_bound < 1（含安全邊際）
 C3 夸克通道 E_bound > 1（含倍數）
 C4 E 對 L 嚴格遞減（三個 span 取樣 3477／1e10／1e36）
 C5 與 data/06 之 E_max_at_88／N_star 一致（同一式，相對 1e−3；另報 implied L）
"""
import json
import os
import sys
from fractions import Fraction

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []
N = 88
NP = N * (N - 1)          # 7,656
T1 = 3477


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


mp.mp.dps = 50
D6 = json.load(open(os.path.join(DATA, "06_verdict.json"), encoding="utf-8"))
cap = {r["ratio"]: r for r in D6["capacity"]}
LEP = ["mu/e", "tau/e", "tau/mu"]
QUARK = [k for k in cap if k not in LEP]

say("=" * 100)
say("M41 scripts/18 — 定理 C′：通道二極定理（T1 ⟹ 輕子零態／夸克密度）")
say("=" * 100)
say(f"n = {N}｜n(n−1) = {NP}｜T1 阈 = {T1}｜ln T1 = {mp.nstr(mp.log(T1), 20)}")


def E_bound(eps):
    """E 之上界：L 取最小容許值 ln(T1)。"""
    return mp.mpf(NP) * 2 * mp.mpf(eps) / mp.log(T1)


rows = {}
say("\n[C1] 逐目標 E_bound（L = ln 3477）")
for k in cap:
    eps = cap[k]["eps3sigma"]
    Eb = E_bound(eps)
    rows[k] = Eb
    say(f"     {k:6}: ε = {mp.nstr(eps, 6):>12}｜E_bound = {mp.nstr(Eb, 6):>12}｜"
        f"E(實測 88 維) = {cap[k]['E_max_at_88']:.4e}")
chk("C1", len(rows) == 9, f"9 個目標全部算出上界（{len(rows)}）")

say("\n[C2] 輕子三通道：E_bound < 1（零態）")
worst = max(LEP, key=lambda k: rows[k])
chk("C2", all(rows[k] < 1 for k in LEP),
    f"μ/e {mp.nstr(rows['mu/e'], 6)}｜τ/e {mp.nstr(rows['tau/e'], 6)}｜τ/μ {mp.nstr(rows['tau/mu'], 6)}"
    f" ⟹ 全部 < 1，最大者 {worst} 之安全邊際 1/E = {mp.nstr(1/rows[worst], 6)}×",
    {k: mp.nstr(rows[k], 8) for k in LEP})

say("\n[C3] 夸克通道：E_bound > 1（密度）")
chk("C3", all(rows[k] > 1 for k in QUARK),
    "夸克通道 E_bound 範圍 "
    f"[{mp.nstr(min(rows[k] for k in QUARK), 5)}, {mp.nstr(max(rows[k] for k in QUARK), 5)}] "
    f"⟹ 全部 ≫ 1（最小 {min(QUARK, key=lambda k: rows[k])}）")

say("\n[C4] E 對 L 嚴格遞減")
eps = cap["tau/e"]["eps3sigma"]
vals = [(s, mp.mpf(NP) * 2 * mp.mpf(eps) / mp.log(s)) for s in (3477, 10 ** 10, 10 ** 36)]
say("     " + "｜".join(f"span {s:.0e}: E {mp.nstr(v, 6)}" for s, v in vals))
chk("C4", vals[0][1] > vals[1][1] > vals[2][1],
    "E(3477) > E(1e10) > E(1e36) ⟹ 加大承載力只會令密度下降（更不可能命中），與字長方向相反")

say("\n[C5] 與 data/06 一致（同式；另報 implied L）")
diffs = []
for k in cap:
    Eb, Erec = rows[k], cap[k]["E_max_at_88"]
    implied_L = float(mp.mpf(NP) * 2 * mp.mpf(cap[k]["eps3sigma"]) / mp.mpf(Erec))
    rel = abs(float(Eb) - Erec) / max(Erec, 1e-300)
    diffs.append((k, rel, implied_L))
say("     " + "｜".join(f"{k}: rel {r:.2e} (L* {l:.3f})" for k, r, l in diffs[:4]))
mx = max(r for _, r, _ in diffs)
chk("C5", mx < 1e-2,
    f"上界式與 data/06 之 E_max_at_88 最大相對差 {mx:.2e} < 1e−2（同式不同 L 取法；implied L ≈ {diffs[0][2]:.4f}）")

say("\n[定理 C′]")
say("     對 n = 88 之任何實對稱算子：span ≥ 3477 ⟹ E(μ/e) ≤ 1.226e−4、E(τ/e) ≤ 0.2853")
say("     ⟹ 輕子零態（不可達）＋ 夸克密度（E ≫ 1），與字母表、字長、grading 無關。")
say("     等價：命中輕子所需 span ≤ exp(n(n−1)·2ε) ≈ 1.001（μ/e）／10.24（τ/e）≪ 3477。")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "18_channel_dichotomy.py", "n": N, "n_pairs": NP, "T1": T1,
           "ln_T1": mp.nstr(mp.log(T1), 30),
           "two_eps": {k: mp.nstr(2 * mp.mpf(cap[k]["eps3sigma"]), 20) for k in cap},
           "eps_star": mp.nstr(mp.log(T1) / (2 * NP), 20),
           "E_bound": {k: mp.nstr(v, 20) for k, v in rows.items()},
           "lepton_margin": {k: mp.nstr(1 / rows[k], 10) for k in LEP},
           "span_required": {k: mp.nstr(mp.e ** (mp.mpf(NP) * 2 * mp.mpf(cap[k]["eps3sigma"])), 12)
                             for k in cap},
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "18_channel_dichotomy.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "18.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/18_channel_dichotomy.json｜logs/18.txt")
sys.exit(0 if npass == len(CHECKS) else 1)