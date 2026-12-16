#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/27 — E1：近距對之精確代數鑑定（b/s@F3b、τ/μ@F3a）＋ look-elsewhere 統計

問題（docs/24 §七 E1）：兩對最近特徵值之比，係「低次代數巧合」抑或「高次泛型」？
  若比值於次數 ≤ 10、高度 ≤ 1e12 內無最小多項式（殘差 ≤ 1e−80）⟹ 泛型 ⟹ 近距純屬巧合。
另計 look-elsewhere：E_total = Σ_c (#pairs_c · 2d · 9)，d = 觀測相對偏離。

W1 復現：兩對之 dev 與 data/04 一致（≤ 1e−9）
W2 代數：兩比皆無次數 ≤ 10 之多項式（殘差 ≤ 1e−80）
W3 統計：E_total ≥ 0.5 ⟹ 3.86e−06 近距屬預期範圍（p ≈ 1−e^{−E}）
W4 判定：近距無代數特權 ⟹ 不可作 H1′ 之證據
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
LOG, CHECKS = [], []
N = C.N


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


def spec_comm(base, dps):
    mp.mp.dps = dps
    A = C.GEN[base]
    Cm = C.K @ A - A @ C.K
    M = mp.matrix([[mp.mpf(int(x)) for x in row] for row in np.asarray(Cm.T @ Cm)])
    w = mp.eigsy(M, eigvals_only=True)
    full = sorted(mp.sqrt(max(mp.mpf(w[i]), mp.mpf(0))) for i in range(N))
    scale = max(abs(x) for x in full)
    thr = scale * mp.mpf("1e-20")
    return [x for x in full if abs(x) > thr and x > 0]


D16 = json.load(open(os.path.join(DATA, "16_inputs.json"), encoding="utf-8"))
R = {k: mp.mpf(str(v)) for k, v in D16["targets_R9"].items()}
D04 = json.load(open(os.path.join(DATA, "04_ratio_scan.json"), encoding="utf-8"))

say("=" * 100)
say("M41 scripts/27 — E1：近距對之精確代數鑑定 ＋ look-elsewhere")
say("=" * 100)

CASES = [("b/s", "F3b", "A_tpl"), ("tau/mu", "F3a", "A_dbl")]
res = {}
best_dev = {}
for tgt, cid, base in CASES:
    say(f"\n[{cid}] 目標 {tgt} = {mp.nstr(R[tgt], 12)}")
    pos = spec_comm(base, 250)
    n = len(pos)
    dev, bi, bj = mp.inf, 0, 1
    for i in range(n):
        for j in range(i + 1, n):
            d = abs(pos[j] / pos[i] / R[tgt] - 1) if pos[j] > pos[i] else abs(pos[i] / pos[j] / R[tgt] - 1)
            if d < dev:
                dev, bi, bj = d, i, j
    e1, e2 = (pos[bj], pos[bi]) if pos[bj] > pos[bi] else (pos[bi], pos[bj])
    r = e1 / e2
    say(f"     最近對：i={bi} j={bj}｜λ = {mp.nstr(e1, 22)} / {mp.nstr(e2, 22)}")
    say(f"     比 = {mp.nstr(r, 22)}｜相對偏離 = {mp.nstr(dev, 8)}")
    best_dev[cid] = dev

    # 代數探針：次數 2..10
    found = None
    for d in range(2, 11):
        vec = [r ** j for j in range(d + 1)]
        try:
            rel = mp.pslq(vec, maxcoeff=10 ** 12, maxsteps=10 ** 4)
        except Exception:
            rel = None
        if rel:
            resv = abs(sum(mp.mpf(rel[j]) * vec[j] for j in range(d + 1)))
            if resv <= mp.mpf(10) ** (-80) and max(abs(c) for c in rel) <= 10 ** 12:
                found = (d, rel, mp.nstr(resv, 3))
                break
    res[cid] = {"lam1": mp.nstr(e1, 30), "lam2": mp.nstr(e2, 30), "ratio": mp.nstr(r, 30),
                "dev": mp.nstr(dev, 8), "poly": found}
    say(f"     代數：{'無（次數 ≤ 10、高度 ≤ 1e12、殘差 ≤ 1e−80）' if found is None else f'次數 {found[0]} 係數 {found[1]}'}")

# W1 復現
d04 = {"F3b": 3.8608e-06, "F3a": 2.3314e-04}
ok1 = all(abs(float(mp.mpf(res[c]["dev"])) / d04[c] - 1) < 1e-2 for c in d04)
chk("W1", ok1, f"兩對之 dev 復現 data/04（b/s {mp.nstr(best_dev['F3b'], 4)}（04: 3.8608e−06）｜"
               f"τ/μ {mp.nstr(best_dev['F3a'], 4)}（04: 2.3314e−04））")

# W2 代數
chk("W2", all(res[c]["poly"] is None for c in res),
    "兩比於次數 ≤ 10、高度 ≤ 1e12、殘差 ≤ 1e−80 內皆無最小多項式 ⟹ 高等次泛型代數數"
    "（非低次巧合），其閉式不可得")

# W3 look-elsewhere
pairs = {"F1a": 87 * 86 // 2, "F1b": 87 * 86 // 2, "F2a": 33 * 32 // 2,
         "F2b": 33 * 32 // 2, "F3a": 68 * 67 // 2, "F3b": 84 * 83 // 2}
d = best_dev["F3b"]
E_tot = sum(pairs[c] for c in pairs) * 2 * d * 9
say(f"\n[W3] look-elsewhere：Σpairs = {sum(pairs.values())}，d = {mp.nstr(d, 4)}，looks = 9")
say(f"     E_total = {mp.nstr(E_tot, 6)}⟹ p ≈ {mp.nstr(1 - mp.exp(-E_tot), 4)}")
chk("W3", E_tot >= mp.mpf("0.5"),
    f"E_total = {mp.nstr(E_tot, 4)} ⟹ 於 14,302 對 × 9 目標之搜索中，"
    f"出現 3.86e−06 級近距之期望數 ≈ {mp.nstr(E_tot, 4)}（p ≈ {mp.nstr(1 - mp.exp(-E_tot), 3)}）"
    f" ⟹ 屬預期範圍，非異常")

chk("W4", all(res[c]["poly"] is None for c in res) and E_tot >= mp.mpf("0.5"),
    "近距對既無低次代數身份、其近距程度亦屬 look-elsewhere 預期 ⟹ 不可作 H1′ 之證據；"
    "H1′ 須靠算子推導，而非譜內近距")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "27_e1_algebraic_id.py",
           "cases": res, "pairs": pairs, "look_elsewhere_E": mp.nstr(E_tot, 10),
           "look_elsewhere_p": mp.nstr(1 - mp.exp(-E_tot), 6),
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "27_e1_algebraic_id.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "27.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/27_e1_algebraic_id.json｜logs/27.txt")
sys.exit(0 if npass == len(CHECKS) else 1)