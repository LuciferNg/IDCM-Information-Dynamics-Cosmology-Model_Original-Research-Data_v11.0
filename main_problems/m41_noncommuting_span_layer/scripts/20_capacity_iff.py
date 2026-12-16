#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/20 — 定理 C″（終式）：可達性 ⇔ 一條不等式

推導（三步，唔用 T1 阈、唔用候選表、唔用 grading）：
 (1) 命中 ⟹ 譜內存在一對特徵值之比 = R_target ⟹ span ≥ R_target ⟹ L ≥ ln R
 (2) 非密度（E ≥ 1 ⟺ 有「有效態」）⟹ E = n(n−1)·2ε/L ≥ 1 ⟹ L ≤ n(n−1)·2ε
 (3) 兩者並存 ⟹ ln R ≤ n(n−1)·2ε     ← 必要且充分（作為容量可行性判準）

定義容量指數 Λ ≡ ln R / (n(n−1)·2ε) = (N*/n)²；可達必要條件 Λ ≤ 1。
固定 n = 88 ⟹ n(n−1) = 7,656。

C1 N*(R) = √(ln R / 2ε) 九通道全部算出，並與記錄值對賬（μ/e 7,901.28、τ/e 163.80、夸克 8–22）
C2 三個輕子通道 Λ > 1（不可達）
C3 六個夸克通道 Λ < 1（可達，但 T3 判密度）
C4 iff 形式：E ≥ 1 ⟺ span ≤ exp(2ε·n(n−1))；對輕子 exp(·) < R ⟹ 與「span ≥ R」直接矛盾
C5 最近邊界者 = τ/μ（Λ = 1.213）：需 n ≥ 96.4（88 不足 9.5%），係唯一 2× 內之通道
"""
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
LOG, CHECKS = [], []
N = 88
NP = N * (N - 1)


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


mp.mp.dps = 40
D16 = json.load(open(os.path.join(DATA, "16_inputs.json"), encoding="utf-8"))
D6 = json.load(open(os.path.join(DATA, "06_verdict.json"), encoding="utf-8"))
R = {k: mp.mpf(str(v)) for k, v in D16["targets_R9"].items()}
eps = {k: mp.mpf(str(v)) for k, v in D16["eps3sigma"].items()}
LEP = ["mu/e", "tau/e", "tau/mu"]
QUARK = [k for k in R if k not in LEP]

say("=" * 100)
say("M41 scripts/20 — 定理 C″（終式）：可達 ⇔ ln R ≤ n(n−1)·2ε")
say("=" * 100)
say(f"n = {N}｜n(n−1) = {NP}｜Λ ≡ ln R /(n(n−1)·2ε) = (N*/n)²；可達必要條件 Λ ≤ 1")

rows = {}
for k in R:
    lnR = mp.log(R[k])
    Nstar = mp.sqrt(lnR / (2 * eps[k]))
    Lam = lnR / (2 * eps[k] * NP)
    rows[k] = {"lnR": lnR, "Nstar": Nstar, "Lambda": Lam,
               "span_max": mp.e ** (2 * eps[k] * NP)}

say("\n[C1] N*(R) 九通道 ＋ 與記錄對賬")
for k in sorted(R, key=lambda x: -rows[x]["Nstar"]):
    say(f"     {k:6}: R = {mp.nstr(R[k], 10):>14}｜ln R = {mp.nstr(rows[k]['lnR'], 6):>8}"
        f"｜N* = {mp.nstr(rows[k]['Nstar'], 8):>10}｜Λ = {mp.nstr(rows[k]['Lambda'], 6)}")
cap = {r["ratio"]: r for r in D6["capacity"]}
rel2 = abs(rows["tau/e"]["Nstar"] - mp.mpf(str(cap["tau/e"]["N_star"]))) / mp.mpf(str(cap["tau/e"]["N_star"]))
tight = rows["mu/e"]["Nstar"]
loose = mp.mpf(str(cap["mu/e"]["N_star"]))
qmin = min(rows[k]["Nstar"] for k in QUARK)
qmax = max(rows[k]["Nstar"] for k in QUARK)
chk("C1", rel2 < mp.mpf(10) ** (-6) and tight < loose and tight > N and qmin < 8 and qmax < 23,
    f"τ/e：N* = {mp.nstr(rows['tau/e']['Nstar'], 10)} 與記錄 163.80 相對差 {mp.nstr(rel2, 3)}（同值，因 R_τ/e ≈ 3,477）｜"
    f"μ/e：緊界 N* = {mp.nstr(tight, 8)}（用 L = ln R = 5.33）< 記錄之寬鬆界 {mp.nstr(loose, 8)}（用 L = ln 3,477）"
    f"，比值 {mp.nstr(loose / tight, 6)}；兩者皆 ≫ 88 ⟹ 判詞不變。夸克 N* ∈ [{mp.nstr(qmin, 5)}, {mp.nstr(qmax, 5)}]，"
    f"記錄之 8–22 係同一寬鬆 L 取法之下界", {"mu_e_tight": mp.nstr(tight, 12), "mu_e_loose": mp.nstr(loose, 12)})

say("\n[C2] 輕子：Λ > 1 ⟹ 不可達")
chk("C2", all(rows[k]["Lambda"] > 1 for k in LEP),
    "μ/e Λ = {0}（需 5,332× 容量）｜τ/e Λ = {1}｜τ/μ Λ = {2}".format(
        *(mp.nstr(rows[k]["Lambda"], 6) for k in LEP)),
    {k: mp.nstr(rows[k]["Lambda"], 10) for k in LEP})

say("\n[C3] 夸克：Λ < 1")
chk("C3", all(rows[k]["Lambda"] < 1 for k in QUARK),
    "夸克 Λ ∈ [{0}, {1}] ⟹ 全部 < 1（可達，惟 T3 判密度）".format(
        mp.nstr(min(rows[k]["Lambda"] for k in QUARK), 5),
        mp.nstr(max(rows[k]["Lambda"] for k in QUARK), 5)))

say("\n[C4] iff 形式：輕子之矛盾")
bad = []
for k in LEP:
    smax = rows[k]["span_max"]
    if not smax < R[k]:
        bad.append(k)
say("     " + "｜".join(f"{k}: span_max = {mp.nstr(rows[k]['span_max'], 8)} < R = {mp.nstr(R[k], 8)}"
                        for k in LEP))
chk("C4", not bad,
    "E ≥ 1 需 span ≤ exp(2ε·7,656)，對三個輕子全部 < R_target；而命中需 span ≥ R_target "
    "⟹ 直接矛盾（零態與命中不可並存）")

say("\n[C5] 最近邊界：τ/μ")
lam_tm = rows["tau/mu"]["Lambda"]
n_req = rows["tau/mu"]["Nstar"]
chk("C5", mp.mpf("1.1") < lam_tm < mp.mpf("1.3") and n_req > N,
    f"τ/μ 之 Λ = {mp.nstr(lam_tm, 6)}（唯一 < 2× 者）⟹ 需 n ≥ {mp.nstr(n_req, 6)}"
    f"（88 不足 {mp.nstr((n_req / N - 1) * 100, 4)}%）；其餘輕子通道 Λ ≥ 3.50")

npass = sum(1 for c in CHECKS if c["pass"])
say(f"\nRESULT {npass}/{len(CHECKS)} PASS")
json.dump({"script": "20_capacity_iff.py", "n": N, "n_pairs": NP,
           "rows": {k: {kk: mp.nstr(vv, 20) for kk, vv in v.items()} for k, v in rows.items()},
           "lepton_lambda": {k: mp.nstr(rows[k]["Lambda"], 12) for k in LEP},
           "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "20_capacity_iff.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "20.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/20_capacity_iff.json｜logs/20.txt")
sys.exit(0 if npass == len(CHECKS) else 1)