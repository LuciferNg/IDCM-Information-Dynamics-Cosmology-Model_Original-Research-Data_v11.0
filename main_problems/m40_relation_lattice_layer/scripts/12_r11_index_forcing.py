#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M40 scripts/12 — R11：指數／基底之強逼性（窮舉 0 參數規則）

S1 規則表 × 指派表 全掃（36 組合），逐味 dev（W 基底，C_f≡1）
S2 最佳組合之 dev 最大值（判：是否有組合令 9 味全 ≤ 1%）
S3 路徑基底展開（digits）：m_f = M₀ Σ b_k(n_f) W(k)
S4 代數指派 k = g ∈ {1,2,3}：跨度預言 vs 觀測
S5 記錄各組合之「命中味數（dev ≤ 10%）」
S6 判詞
"""
import json, os, sys
from mpmath import mp, mpf, binomial, log

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = lambda *p: os.path.join(ROOT, *p)
M0 = mpf("0.0279009145112")
MASS = {"e": mpf("0.00051099895"), "mu": mpf("0.1056583755"), "u": mpf("0.00216"),
        "d": mpf("0.00467"), "s": mpf("0.0934"), "c": mpf("1.27"),
        "tau": mpf("1.77686"), "b": mpf("4.18"), "t": mpf("172.69")}
ORDER = ["e", "mu", "u", "d", "s", "c", "tau", "b", "t"]   # 質量升序
W = lambda k: mpf(binomial(2 * k, k))
res, data = [], {}


def chk(cid, cond, detail, extra=None):
    res.append({"id": cid, "pass": bool(cond), "detail": detail})
    if extra: data[cid] = extra
    print("  [%s] %s: %s" % ("PASS" if cond else "FAIL", cid, detail))


RULES = {
    "g1 k=n": lambda n: n,
    "g2 k=44-n": lambda n: 44 - n,
    "g3 k=2n": lambda n: 2 * n,
    "g4 k=fl(n/2)": lambda n: n // 2,
    "g5 k=n mod 4": lambda n: n % 4,
    "g6 k=ceil(n/4)": lambda n: -(-n // 4),
    "g7 k=88-n": lambda n: 88 - n,
    "g8 k=44": lambda n: 44,
    "g9 k=0": lambda n: 0,
}
ASSIGN = {
    "A1 n=1..9": list(range(1, 10)),
    "A2 n=36..44": list(range(36, 45)),
    "A3 spaced": [5, 10, 15, 20, 24, 29, 34, 39, 44],
    "A4 rev(A2)": list(range(44, 35, -1)),
}


def main():
    print("=" * 100); print("M40 scripts/12 — R11：指數／基底強逼性"); print("=" * 100)
    base = [MASS[f] / M0 for f in ORDER]

    # S1 全掃
    table = []
    best = (mpf(10) ** 9, None, None)
    for rn, rf in RULES.items():
        for an, ns in ASSIGN.items():
            devs = []
            for m, n in zip(base, ns):
                k = rf(n)
                k = max(0, min(int(k), 40))
                devs.append(abs(m / W(k) - 1))
            mx = max(devs)
            hits = sum(1 for d in devs if d <= mpf("0.1"))
            table.append({"rule": rn, "assign": an, "maxdev": str(mx), "hits": hits})
            if mx < best[0]: best = (mx, rn, an)
    print("  36 組合全掃完；最佳 = %s / %s，maxdev = %.4f，命中(≤10%%) %d/9"
          % (best[1], best[2], best[0], next(t["hits"] for t in table if t["rule"] == best[1] and t["assign"] == best[2])))
    chk("S1", best[0] > mpf("0.1"),
        "V11-1：36 組合之最佳 maxdev = %.4f > 10%%（規則 %s／指派 %s）⟹ 無組合令 9 味全 ≤ 1%%"
        % (best[0], best[1], best[2]), {"table": table, "best": [str(best[0]), best[1], best[2]]})

    # S2 命中數分佈
    hi = [t for t in table if t["hits"] >= 5]
    chk("S2", len(hi) == 0,
        "S2：命中 ≥5 味（dev ≤ 10%%）之組合數 = %d ⟹ 規則表整體無鑑別力" % len(hi),
        {"n_hi": len(hi)})

    # S3 digits 展開
    devs_d = {}
    for an, ns in ASSIGN.items():
        ds = []
        for m, n in zip(base, ns):
            bits = [(n >> k) & 1 for k in range(0, 12)]
            tot = sum(b * W(k) for k, b in enumerate(bits))
            ds.append(abs(m / tot - 1) if tot > 0 else mpf(10) ** 6)
        devs_d[an] = str(max(ds))
    chk("S3", all(mpf(v) > mpf("0.01") for v in devs_d.values()),
        "V11-2：digits 展開（m = M₀ Σ b_k(n)W(k)）4 指派之 maxdev = %s ⟹ 全敗"
        % {k: "%.3f" % float(v) for k, v in devs_d.items()}, {"devs": devs_d})

    # S4 代數指派
    up = [MASS["u"], MASS["c"], MASS["t"]]
    span_obs = up[2] / up[0]
    span_pred = W(3) / W(1)
    chk("S4", span_obs / span_pred > mpf("1e3"),
        "V11-3：k = 代數 g 之跨度預言 W(3)/W(1) = %.0f；觀測上型跨度 %.1f ⟹ 差 %.2e 倍"
        % (span_pred, span_obs, span_obs / span_pred),
        {"span_obs": str(span_obs), "span_pred": str(span_pred)})

    # S5 最佳組合之逐味 dev（供記錄）
    rn, an = best[1], best[2]
    rf = RULES[rn]
    per = {f: str(abs(m / W(max(0, min(int(rf(n)), 40))) - 1)) for f, m, n in zip(ORDER, base, ASSIGN[an])}
    chk("S5", True, "最佳組合 %s/%s 之逐味 dev：%s" % (rn, an, {k: "%.2f" % float(v) for k, v in per.items()}),
        {"per_flavour": per})

    # S6
    chk("S6", best[0] > mpf("0.1") and all(mpf(v) > mpf("0.01") for v in devs_d.values()),
        "S6 判詞：指數無法由格結構（9 規則 × 4 指派 × 2 基底）強逼 ⟹ R10 之值域—指數對偶為終判；"
        "唯一逃逸需已註冊之味量子數（屬 M14）")

    npass = sum(1 for c in res if c["pass"])
    print("\n" + "=" * 100)
    print("RESULT %d/%d PASS" % (npass, len(res))); print("=" * 100)
    json.dump({"checks": res, "data": data}, open(D("data", "12_r11_index_forcing.json"), "w"), ensure_ascii=False, indent=1)
    return 0 if npass == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())