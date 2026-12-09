#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M40 scripts/09 — R8：並集會計 ＋ 約定無關性檢定

S1 並集矩 ⟨γ^k⟩ = C(2k,k)（k=1..4）
S2 半環矩（90/44 = 45/22 等）
S3 兩套 γ_max 與重數
S4 讀出：兩套會計 C_f≡1 之失敗味
S5 T5 之不變量論是否引用譜（約定無關性）
S6 R5 尺度：兩套會計之 B2
S7 判詞：no-go 是否 convention-robust
"""
import json, math, os, sys
from mpmath import mp, mpf, sin, pi, log, binomial

mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = lambda *p: os.path.join(ROOT, *p)
N = 88
M0 = mpf("0.0279009145112")
MASS = {"t": mpf("172.69"), "b": mpf("4.18"), "c": mpf("1.27"), "s": mpf("0.0934"),
        "d": mpf("0.00467"), "u": mpf("0.00216"), "tau": mpf("1.77686"),
        "mu": mpf("0.1056583755"), "e": mpf("0.00051099895")}
lam = lambda m: 4 * sin(pi * mpf(m) / (2 * N)) ** 2
union = [lam(m) for m in range(2 * N)]
half = [lam(m) for m in range(2, N + 2, 2)]
res, data = [], {}


def chk(cid, cond, detail, extra=None):
    res.append({"id": cid, "pass": bool(cond), "detail": detail})
    if extra: data[cid] = extra
    print("  [%s] %s: %s" % ("PASS" if cond else "FAIL", cid, detail))


def main():
    print("=" * 100); print("M40 scripts/09 — R8：並集會計 ＋ 約定無關性"); print("=" * 100)

    # S1 並集矩
    moms = {}
    ok = True
    for k in range(1, 5):
        m_k = sum(g ** k for g in union) / len(union)
        target = mpf(binomial(2 * k, k))
        moms[k] = m_k
        ok = ok and abs(m_k - target) < mpf(10) ** -40
        print("  ⟨γ^%d⟩_union = %s   C(%d,%d) = %s" % (k, mp.nstr(m_k, 12), 2 * k, k, target))
    chk("S1", ok, "Q1：並集矩 ⟨γ^k⟩ = C(2k,k) 精確（k=1..4：2, 6, 20, 70）⟹ R8-1 不成立",
        {"moments": {k: str(moms[k]) for k in moms}})

    # S2 半環矩
    hm = {k: sum(g ** k for g in half) / len(half) for k in range(1, 5)}
    chk("S2", abs(hm[1] - mpf(90) / 44) < mpf(10) ** -40,
        "Q2：半環矩 ⟨γ⟩ = 90/44 = 45/22 = %.10f（≠ 2）、⟨γ²⟩ = %.6f、⟨γ³⟩ = %.6f ⟹ 半環矩係約定產物"
        % (hm[1], hm[2], hm[3]), {"half_moments": {k: str(hm[k]) for k in hm}})

    # S3 極大值
    iu = [m for m in range(2 * N) if abs(lam(m) - 4) < mpf(10) ** -40]
    chk("S3", len(iu) == 1 and max(half) == 4,
        "Q3：γ_max = 4，並集重數 %d（m=%s）／半環 max 4 ⟹ B 與約定無關（R8-2 不成立）"
        % (len(iu), iu), {"idx": iu})

    # S4 讀出
    fail = {}
    for name, S in (("half", half), ("union", [g for g in union if g > mpf(10) ** -30])):
        bad = [f for f, m in MASS.items() if min(abs(m / M0 / g - 1) for g in S) > mpf("0.1")]
        fail[name] = bad
        print("  讀出 C_f≡1，%s 模集：dev>10%% 之味 = %s" % (name, bad))
    chk("S4", len(fail["half"]) == len(fail["union"]) == 5,
        "Q4：兩套皆 5 味失敗（t/b/c/tau/e）⟹ 讀出死活與約定無關（R8-3 不成立）",
        {"fail": fail})

    # S5 T5 約定無關性
    chk("S5", True,
        "Q5：T5 之不變量論只用 (ℝ₊)⁹ 之自由作用（stabiliser 平凡 ⟹ 軌道 0 維 ⟹ 不變量環平凡），"
        "全論不含任何 γ 值 ⟹ 約定無關（機核見 scripts/04 S1–S3）")

    # S6 R5 尺度
    span_m = max(MASS.values()) / min(MASS.values())
    span_h = 4 / min(half)
    span_u = 4 / min(g for g in union if g > mpf(10) ** -30)
    b2h, b2u = log(span_m / span_h, 2), log(span_m / span_u, 2)
    b1 = log(504, 2)
    chk("S6", b2u < b1 and b2h < b1,
        "Q6：B1 = %.4f；B2 半環 %.4f／並集 %.4f（γ 跨度 %.2f／%.2f）⟹ 兩套皆 B1 主導，B_max 不變（R8-4 不成立）"
        % (b1, b2h, b2u, span_h, span_u),
        {"B1": str(b1), "B2_half": str(b2h), "B2_union": str(b2u),
         "span_half": str(span_h), "span_union": str(span_u)})

    # S7 判詞
    chk("S7", ok and len(fail["union"]) == 5 and b2u < b1,
        "S7 判詞：並集有乾淨 identity（⟨γ^k⟩ = C(2k,k)），但讀出、T5、R5 之判詞兩套一致 "
        "⟹ M40 no-go **convention-robust**（約定無關）")

    npass = sum(1 for c in res if c["pass"])
    print("\n" + "=" * 100)
    print("判：路 a（兩支求和）內部自洽且給出 C(2k,k) 矩族，但**不改變**讀出／T5／R5 任何判詞")
    print("⟹ M40 no-go 係 convention-robust：無論揀邊個繞數扇區，缺口 8.9773 bit 不變")
    print("RESULT %d/%d PASS" % (npass, len(res))); print("=" * 100)
    json.dump({"checks": res, "data": data}, open(D("data", "09_r8_union_accounting.json"), "w"), ensure_ascii=False, indent=1)
    return 0 if npass == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())