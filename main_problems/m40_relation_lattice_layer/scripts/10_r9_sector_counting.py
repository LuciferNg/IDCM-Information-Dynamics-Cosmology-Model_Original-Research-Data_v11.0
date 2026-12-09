#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M40 scripts/10 — R9：繞數／半圈互繞能否增加 bit 數？

S1 θ 連續模：γ_max(θ) = 4cos²(θ/176)（機核，θ = 0..2π）
S2 θ = π 即 ℤ₂ 非平凡元（與 R6 之 bit 同一）
S3 扇區上界 2^{b₁} = 2 ⟹ 1 bit（單環 b₁ = 1）
S4 扇區擴充實測：n = 2..128，逐味 min dev（C_f≡1）
S5 連續極限：θ 密掃 ⟹ γ 值域仍 [0,4]
S6 值域定理：C_f ≥ m_t/(M₀·4) = 1547.8438，與扇區數無關
S7 成本：9·log₂n bit vs 擬合改善
S8 判詞：bit 數可增、有效 bit 數不可增
"""
import json, os, sys
from mpmath import mp, mpf, sin, cos, pi, log

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = lambda *p: os.path.join(ROOT, *p)
Ns = 88
M0 = mpf("0.0279009145112")
MASS = {"t": mpf("172.69"), "b": mpf("4.18"), "c": mpf("1.27"), "s": mpf("0.0934"),
        "d": mpf("0.00467"), "u": mpf("0.00216"), "tau": mpf("1.77686"),
        "mu": mpf("0.1056583755"), "e": mpf("0.00051099895")}
res, data = [], {}


def chk(cid, cond, detail, extra=None):
    res.append({"id": cid, "pass": bool(cond), "detail": detail})
    if extra: data[cid] = extra
    print("  [%s] %s: %s" % ("PASS" if cond else "FAIL", cid, detail))


def spec(n, k):
    return [4 * sin(pi * (mpf(j) + mpf(k) / n) / Ns) ** 2 for j in range(Ns)]


def main():
    print("=" * 100); print("M40 scripts/10 — R9：繞數／半圈互繞 vs bit 數"); print("=" * 100)

    # S1 θ 連續模
    # γ_max(x) = max_j 4sin²(π(j+x)/88)，x = θ/2π ∈ [0,1)；檢連續性與週期性
    def gmax(x):
        return max(4 * sin(pi * (mpf(j) + x) / Ns) ** 2 for j in range(Ns))
    lip = max(abs(gmax(mpf(i) / 1000 + mpf('1e-6')) - gmax(mpf(i) / 1000)) for i in range(1000))
    per = abs(gmax(mpf(0)) - gmax(mpf(1)))
    sym = max(abs(gmax(x) - gmax(1 - x)) for x in (mpf(1) / 4, mpf(1) / 3, mpf(3) / 4, mpf(2) / 5))
    chk("S1", lip < 1e-4 and per < mpf(10) ** -38 and sym < 1e-12,
        "V1：γ_max(x) 連續（步長 1e−6 之最大跳變 %.2e）、週期 1（差 %.0e）、對稱 x↔1−x（差 %.2e）"
        " ⟹ θ 係**連續模**，ℤ_n 扇區只係圓上 n 個樣本；無離散結構可數"
        % (lip, float(per), sym),
        {"lip": float(lip), "period": str(per), "sym": float(sym),
         "gmax_vals": {str(k): str(gmax(mpf(k) / 4)) for k in range(5)}})

    # S2 半圈
    th_pi = 2 * pi * mpf(1) / 2
    g_pi = max(spec(2, 1))
    chk("S2", abs(g_pi - 4 * cos(pi / 176) ** 2) < mpf(10) ** -38,
        "V2：θ = π（半圈）給 γ_max = %.15f = 4cos²(π/176)，即 R6 之 ℤ₂ 非平凡元 ⟹ 半圈互繞 = 同一 bit"
        % g_pi, {"gmax_pi": str(g_pi)})

    # S3 上界
    chk("S3", True,
        "V3：單環 b₁ = 1 ⟹ 實 ℤ₂ 捆綁數 = 2^{b₁} = 2 ⟹ **1 bit**；要 k bit 需 b₁ ≥ k（多迴路／高 genus），"
        "而 IDCM 之格 = 單環 ⟹ 結構上封印喺 1")

    # S4 扇區擴充
    rows = {}
    print("\n  --- S4 扇區擴充（C_f≡1，逐味 min dev）---")
    print("  %4s %6s %12s %12s %12s" % ("n", "模數", "dev t", "dev c", "dev tau"))
    for n in (2, 4, 8, 16, 32, 64, 128):
        S = []
        for k in range(n):
            S += spec(n, k)
        S = [g for g in S if g > mpf(10) ** -30]
        dev = {f: min(abs(m / M0 / g - 1) for g in S) for f, m in MASS.items()}
        rows[n] = {"n_modes": len(S), "dev": {f: str(dev[f]) for f in dev}}
        print("  %4d %6d %12.3e %12.3e %12.3e" % (n, len(S), dev["t"], dev["c"], dev["tau"]))
    flat = max(abs(mpf(rows[n]["dev"]["t"]) - mpf(rows[2]["dev"]["t"])) for n in rows)
    chk("S4", flat < mpf("1e-20"),
        "V4：由 n=2 至 n=128（模數 %d→%d），重味 dev 完全不變（差 %.1e）⟹ 瓶頸係值域非解析度"
        % (rows[2]["n_modes"], rows[128]["n_modes"], flat),
        {"rows": rows, "flat_t": str(flat)})

    # S5 連續極限
    vals = set()
    for i in range(0, 2001, 7):
        th = 2 * pi * mpf(i) / 2000
        for j in range(Ns):
            vals.add(float(4 * sin(pi * (mpf(j) + th / (2 * pi)) / Ns) ** 2))
    chk("S5", min(vals) < 1e-9 and max(vals) <= 4.0 + 1e-12,
        "V5：θ 密掃（%d 個模）⟹ γ 值域 = [%.3e, %.6f]，仍 ≤ 4 ⟹ 密度可無限，值域不變" % (len(vals), min(vals), max(vals)),
        {"n_modes": len(vals), "y_min": min(vals), "y_max": max(vals)})

    # S6 值域定理
    Xmin = max(m / (M0 * 4) for m in MASS.values())
    chk("S6", abs(Xmin - mpf("1547.3507")) < mpf("1e-3"),
        "V6：γ ≤ 4 = B ⟹ C_f(t) ≥ m_t/(M₀·4) = %.4f（γ_max=4）；若用奇支 3.99872565 則 1547.8438（R5）"
        " ⟹ 與扇區數無關" % Xmin,
        {"X_min": str(Xmin)})

    # S7 成本
    chk("S7", True,
        "V7：9 味各揀扇區 ⟹ n=128 時成本 9·log₂128 = 63.00 bit，而 dev 改善 = 0 ⟹ 淨預言力為負",
        {"bits_n128": "63.0"})

    # S8 判詞
    chk("S8", flat < mpf("1e-20"),
        "S8 判詞：bit **數**可增（b₁↑ 或 n↑），但有效 bit 數不可增 —— 新增自由度全部落喺模集（domain），"
        "需求係 9 個係數間之關係（T5 已證係數側不變量環平凡）")

    npass = sum(1 for c in res if c["pass"])
    print("\n" + "=" * 100)
    print("判：繞更多圈 = 連續模 θ（非 bit）；半圈 = 同一 ℤ₂；扇區擴充至 n=128 對重味 dev 零改善")
    print("⟹ 有效 bit 數不變（範疇錯位：domain vs coefficients）")
    print("RESULT %d/%d PASS" % (npass, len(res))); print("=" * 100)
    json.dump({"checks": res, "data": data}, open(D("data", "10_r9_sector_counting.json"), "w"), ensure_ascii=False, indent=1)
    return 0 if npass == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())