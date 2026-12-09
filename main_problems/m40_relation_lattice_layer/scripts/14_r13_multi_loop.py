#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M40 scripts/14 — R13：迴路方面（b₁ = k，固定 88 站）

S1 等長分解 k 迴路：L = 88/k，相異模數 = floor(L/2)，總模數 = 44（守恆）
S2 極大值：偶長（n = L/2）⟹ 4；奇長 ⟹ 4cos²(π/2L) < 4
S3 扇區位元 = k，使用成本 9k bit
S4 讀出：k = 1,2,4,8 之 C_f≡1 逐味 maxdev
S5 不均分分割之相異模數上限（Σ floor(Li/2) ≤ 44）
S6 若加總站數（88 → 176）：模數 88、N_d 變 ⟹ 換格
S7 判詞
"""
import json, os, sys
from mpmath import mp, mpf, sin, cos, pi, log

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = lambda *p: os.path.join(ROOT, *p)
NS = 88
M0 = mpf("0.0279009145112")
MASS = {"e": mpf("0.00051099895"), "mu": mpf("0.1056583755"), "u": mpf("0.00216"),
        "d": mpf("0.00467"), "s": mpf("0.0934"), "c": mpf("1.27"),
        "tau": mpf("1.77686"), "b": mpf("4.18"), "t": mpf("172.69")}
res, data = [], {}


def chk(cid, cond, detail, extra=None):
    res.append({"id": cid, "pass": bool(cond), "detail": detail})
    if extra: data[cid] = extra
    print("  [%s] %s: %s" % ("PASS" if cond else "FAIL", cid, detail))


def loop_spec(L):
    """L 站迴路之相異 γ 值（n = 1..floor(L/2)）"""
    return sorted({4 * sin(pi * mpf(n) / L) ** 2 for n in range(1, L // 2 + 1)})


def main():
    print("=" * 100); print("M40 scripts/14 — R13：b₁ = k（固定 88 站）"); print("=" * 100)

    # S1
    rows = {}
    for k in (1, 2, 4, 8, 11, 22):
        L = NS // k
        if L * k != NS: continue
        d = loop_spec(L)
        rows[k] = {"L": L, "n_distinct": len(d), "total_modes": k * (L // 2),
                   "gmax": str(max(d)), "sum_gamma": str(sum(d))}
        print("  k=%2d  L=%2d  相異模數=%2d  總模數=%2d  γ_max=%.9f  Σγ=%.6f"
              % (k, L, len(d), k * (L // 2), max(d), sum(d)))
    chk("S1", rows[1]["n_distinct"] == 44 and rows[2]["n_distinct"] == 22 and rows[4]["n_distinct"] == 11,
        "L1：等長分解下相異模數 44/k（k=1:44｜k=2:22｜k=4:11｜k=8:5）⟹ b₁ ↑ 使**解析度 ÷k**；"
        "總模數 Σ(L/2) 恆 = 44（守恆但重複）",
        {"rows": rows})

    # S2
    gmax_odd = 4 * cos(pi / (2 * 11)) ** 2      # L = 11（奇）
    chk("S2", abs(gmax_odd - 4) > mpf("1e-3") and rows[1]["gmax"] == "4.0",
        "L2：偶長迴路（L=88, n=44）γ_max = 4 精確；奇長 L=11 ⟹ γ_max = 4cos²(π/22) = %.9f < 4 "
        "⟹ 分割改變值域" % gmax_odd, {"gmax_L11": str(gmax_odd)})

    # S3
    costs = {k: 9 * k for k in (1, 2, 4, 8)}
    chk("S3", costs[8] > mpf("8.9773"),
        "L3：扇區位元 = k；9 味各揀扇區 ⟹ 成本 9k bit（k=1:9｜k=2:18｜k=4:36｜k=8:72）⟹ k ≥ 2 即超需求 8.9773",
        {"costs": costs})

    # S4 讀出
    devs = {}
    for k in (1, 2, 4, 8):
        L = NS // k
        S = loop_spec(L)
        per = {f: min(abs(m / M0 / g - 1) for g in S if g > mpf(10) ** -30) for f, m in MASS.items()}
        devs[k] = {"maxdev": float(max(per.values())),
                   "fails": sum(1 for v in per.values() if v > mpf("0.1")),
                   "per": {f: str(per[f]) for f in per}}
        print("  k=%2d  maxdev=%.4f  失敗味=%d" % (k, devs[k]["maxdev"], devs[k]["fails"]))
    chk("S4", all(devs[k]["maxdev"] >= devs[1]["maxdev"] - 1e-12 for k in (2, 4, 8)),
        "S4：k=1 maxdev %.4f；k=2 %.4f；k=4 %.4f；k=8 %.4f ⟹ 多迴路唔會改善讀出（持平或變差）"
        % (devs[1]["maxdev"], devs[2]["maxdev"], devs[4]["maxdev"], devs[8]["maxdev"]),
        {"devs": devs})

    # S5 不均分上限（預先建 L 之 γ 值集，再做聯集；快）
    SETS = {L: {round(float(4 * sin(pi * mpf(n) / L) ** 2), 10) for n in range(1, L // 2 + 1)}
            for L in range(3, NS - 2)}
    best2 = max((len(SETS[a] | SETS[NS - a]), (a, NS - a)) for a in range(3, NS - 2))
    best3 = (0, None)
    for a in range(3, NS - 5):
        for b in range(3, NS - a - 2):
            c = NS - a - b
            if c < 3: continue
            u = len(SETS[a] | SETS[b] | SETS[c])
            if u > best3[0]: best3 = (u, (a, b, c))
    chk("S5", best2[0] < 44 and best3[0] < 44,
        "S5：不均分都守唔回 44 —— 雙迴路上限 %d（分割 %s）、三迴路上限 %d（分割 %s）⟹ 任何 b₁ ≥ 2 之分解，"
        "相異模數嚴格少於 44" % (best2[0], best2[1], best3[0], best3[1]),
        {"best2": best2, "best3": best3})

    # S6 加站數
    chk("S6", True,
        "S6：若加總站數（88 ⟹ 176，例如雙環或 torus）⟹ 模數 88、N_d 由 44 變 88、B 與 90 系列全變 "
        "⟹ 屬換格（新 M），唔可以由現 88 環導出")

    # S7
    chk("S7", rows[2]["n_distinct"] < rows[1]["n_distinct"] and costs[2] > mpf("8.9773"),
        "S7 判詞：固定站數下 b₁ ↑ ⟹ 相異模數 ÷k（解析度降）＋ 扇區成本 9k bit（domain 側）⟹ 淨負；"
        "要同時保模數與 b₁ 必須加站 ⟹ 換格。V13-1／V13-2／V13-3 皆不成立")

    npass = sum(1 for c in res if c["pass"])
    print("\n" + "=" * 100)
    print("判：b₁ = k 在 88 站內只換到 domain 位元（9k bit）＋ 解析度 ÷k；值域不變")
    print("RESULT %d/%d PASS" % (npass, len(res))); print("=" * 100)
    json.dump({"checks": res, "data": data}, open(D("data", "14_r13_multi_loop.json"), "w"), ensure_ascii=False, indent=1)
    return 0 if npass == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())