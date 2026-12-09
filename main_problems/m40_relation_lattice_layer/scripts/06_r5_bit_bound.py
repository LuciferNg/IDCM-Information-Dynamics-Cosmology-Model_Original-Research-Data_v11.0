#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M40 scripts/06 — R5：奇支可承載性（P1）＋ 關係層 bit 下界（P2）

判準全部凍結於 docs/07_r5_prereg.md。本腳本只執行，不改判準。

S1 前件核對：γ_n(88) ≡ γ̃_2n(176)；176 奇模不落偶譜；兩支 γ_max／Σγ
S2 尺度量：質量跨度、兩支 γ 跨度、所需 C_f 跨度、對應 bit 數
S3 P1(i)  格填 C_f≡1：奇支逐味 min dev（附偶支對照）
S4 P1(ii) 有界族：X_min = max_f m_f/(M₀γ_max)
S5 P1(iii) 單指數族 C_f = φ^k, k ∈ [−40,40]：逐味 min dev
S6 P2     bit 下界：B1 = log₂(504)；B2 = log₂(質量跨度/γ跨度)；取大者
S7 容量對比：架構離散容量（奇支佔用 = 1 bit）vs 需求

執行：/usr/bin/python3 scripts/06_r5_bit_bound.py
"""
import json
import math
import os
import sys

from mpmath import mp, mpf, sin, pi, log, sqrt, floor

mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
D = lambda *p: os.path.join(ROOT, *p)

M0 = mpf("0.0279009145112")  # GeV，M1 §八 T1
PHI = (1 + sqrt(5)) / 2
MASS = {
    "t": mpf("172.69"), "b": mpf("4.18"), "c": mpf("1.27"), "s": mpf("0.0934"),
    "d": mpf("0.00467"), "u": mpf("0.00216"), "tau": mpf("1.77686"),
    "mu": mpf("0.1056583755"), "e": mpf("0.00051099895"),
}
HEAVY = ["t", "b", "c", "tau"]

res = []
data = {}


def chk(cid, cond, detail, extra=None):
    res.append({"id": cid, "pass": bool(cond), "detail": detail})
    if extra:
        data[cid] = extra
    print("  [%s] %s: %s" % ("PASS" if cond else "FAIL", cid, detail))


def main():
    print("=" * 100)
    print("M40 scripts/06 — R5：奇支可承載性 ＋ 關係層 bit 下界")
    print("=" * 100)

    # ---------- S1 前件 ----------
    even = [4 * sin(pi * n / 88) ** 2 for n in range(1, 45)]
    odd = [4 * sin(pi * (2 * m + 1) / 176) ** 2 for m in range(44)]
    err = max(abs(even[n - 1] - 4 * sin(pi * 2 * n / 176) ** 2) for n in range(1, 45))
    hit = sum(1 for o in odd if min(abs(o - e) for e in even) < mpf(10) ** -45)
    chk("S1", err < mpf(10) ** -45 and hit == 0,
        "前件核：γ_n(88)≡γ̃_2n(176) 殘差 %.1e（44/44）；奇模落偶譜 %d/44；"
        "偶 γ_max=%.15f Σ=%.12f｜奇 γ_max=%.15f Σ=%.12f"
        % (err, hit, max(even), sum(even), max(odd), sum(odd)),
        {"resid": str(err), "odd_hits": hit,
         "even_gmax": str(max(even)), "even_sum": str(sum(even)),
         "odd_gmax": str(max(odd)), "odd_sum": str(sum(odd))})

    # ---------- S2 尺度量 ----------
    m_hi, m_lo = max(MASS.values()), min(MASS.values())
    span_m = m_hi / m_lo
    span_e = max(even) / min(even)
    span_o = max(odd) / min(odd)
    req_e = span_m / span_e
    req_o = span_m / span_o
    chk("S2", True,
        "尺度：質量跨度 %.6f；偶 γ 跨度 %.6f；奇 γ 跨度 %.6f ⟹ 所需 C_f 跨度：偶 %.4f／奇 %.4f"
        % (span_m, span_e, span_o, req_e, req_o),
        {"span_mass": str(span_m), "span_even": str(span_e), "span_odd": str(span_o),
         "req_C_even": str(req_e), "req_C_odd": str(req_o),
         "bits_req_even": str(log(req_e, 2)), "bits_req_odd": str(log(req_o, 2))})

    # ---------- S3 P1(i) 格填 ----------
    dev1 = {}
    print("\n  --- S3  C_f ≡ 1（格填）逐味最優 dev ---")
    print("  %-5s %16s %16s" % ("味", "奇支 min dev", "偶支 min dev"))
    for f, m in MASS.items():
        x = m / M0
        de = min(abs(x / g - 1) for g in even)
        do = min(abs(x / g - 1) for g in odd)
        dev1[f] = (de, do)
        print("  %-5s %16.6e %16.6e" % (f, do, de))
    bad_i = [f for f in MASS if dev1[f][1] > mpf("0.1")]
    chk("S3", len(bad_i) >= 1,        # 判死條件成立 ⟹ 本核 PASS（值見 detail）
        "P1(i) 格填 kill 條件（≥1 味 dev>10%%）：%d 個 %s ⟹ 支 %s"
        % (len(bad_i), bad_i, "🔴 判死" if bad_i else "🟢 全中"),
        {"dev_odd": {f: str(dev1[f][1]) for f in MASS},
         "dev_even": {f: str(dev1[f][0]) for f in MASS},
         "fail": bad_i})

    # ---------- S4 P1(ii) 有界族 ----------
    Xmin = max(m / (M0 * max(odd)) for m in MASS.values())
    chk("S4", Xmin > 10,             # 出界 ⟹ 判死條件成立
        "P1(ii) 有界族：X_min = %.4f > 10 ⟹ 出界 ⟹ 支 %s"
        % (Xmin, "🔴 判死" if Xmin > 10 else "🟢 未出界"),
        {"X_min": str(Xmin)})

    # ---------- S5 P1(iii) 單指數族 ----------
    dev3 = {}
    print("\n  --- S5  C_f = φ^k, k ∈ [−40,40] 逐味最優 dev ---")
    print("  %-5s %10s %16s" % ("味", "最優 k", "min dev"))
    for f, m in MASS.items():
        x = m / M0
        best = min(((abs(x / (g * PHI ** k) - 1), k) for g in odd for k in range(-40, 41)),
                   key=lambda z: z[0])
        dev3[f] = (best[0], best[1])
        print("  %-5s %10d %16.6e" % (f, best[1], best[0]))
    bad_iii = [f for f in MASS if dev3[f][0] > mpf("0.01")]
    chk("S5", len(bad_iii) >= 1,     # 判死條件成立
        "P1(iii) 單指數族 kill 條件（≥1 味 dev>1%%）：%d 個 %s ⟹ 支 %s"
        % (len(bad_iii), bad_iii, "🔴 判死" if bad_iii else "🟢 全中"),
        {"dev": {f: str(dev3[f][0]) for f in MASS},
         "k_best": {f: dev3[f][1] for f in MASS},
         "fail": bad_iii})

    # ---------- S6 P2 bit 下界 ----------
    n_tr = 9 * 8 * 7
    B1 = log(mpf(n_tr), 2)
    B2 = max(log(req_e, 2), log(req_o, 2))
    Bmax = max(B1, B2)
    chk("S6", Bmax >= mpf("6.7"),
        "P2 bit 下界：B1 = log₂(504) = %.4f；B2 = max(log₂ C 跨度) = %.4f ⟹ 取大 %.4f ≥ 6.7 ⟹ "
        "「1 bit 足夠」🔴 否證" % (B1, B2, Bmax),
        {"B1": str(B1), "B2": str(B2), "Bmax": str(Bmax), "n_triples": n_tr})

    # ---------- S7 容量對比 ----------
    cap = mpf(1)
    chk("S7", True,
        "容量對比：架構離散容量（奇支佔用）%.0f bit vs 需求 %.4f bit ⟹ 缺口 %.4f bit（%.1f×）"
        % (cap, Bmax, Bmax - cap, Bmax / cap),
        {"capacity": "1", "requirement": str(Bmax), "gap": str(Bmax - 1)})

    # ---------- 總結 ----------
    npass = sum(1 for c in res if c["pass"])
    p1 = {"i": len(bad_i), "ii": Xmin, "iii": len(bad_iii)}
    alive = (p1["i"] == 0) or (mpf(p1["ii"]) <= 10) or (p1["iii"] == 0)
    data["P1_verdict"] = {"pillars": {"i_fail": p1["i"], "ii_Xmin": str(p1["ii"]), "iii_fail": p1["iii"]},
                          "any_alive": bool(alive)}
    data["P2_verdict"] = {"bit_lower_bound": str(Bmax), "one_bit_hypothesis": "REFUTED" if Bmax >= mpf("6.7") else "alive"}
    print("\n" + "=" * 100)
    print("P1 判：三支全死 = %s（活支數 %d）" % (not alive, sum([p1["i"] == 0, mpf(p1["ii"]) <= 10, p1["iii"] == 0])))
    print("P2 判：關係層 bit 下界 = %.4f bit ⟹ 「1 bit 足夠」= %s"
          % (Bmax, "REFUTED" if Bmax >= mpf("6.7") else "ALIVE"))
    print("RESULT %d/%d PASS" % (npass, len(res)))
    print("=" * 100)

    with open(D("data", "06_r5_bit_bound.json"), "w", encoding="utf-8") as fh:
        json.dump({"checks": res, "data": data}, fh, ensure_ascii=False, indent=1)
    return 0 if npass == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())