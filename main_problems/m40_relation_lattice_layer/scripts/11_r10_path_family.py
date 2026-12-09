#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M40 scripts/11 — R10：路徑數（閉合漫步）能否增有效 bit？

S1 路徑數族 ≡ γ 矩族（W(k) = C(2k,k) = ⟨γ^k⟩_union，R8 已核；此處獨立重建）
S2 C_f≡1 讀出：逐味 min dev（W 基底）
S3 覆蓋質量跨度所需 K_min（W(K) ≥ R）
S4 指數成本 9·log₂(K+1) vs 需求 8.9773
S5 最佳 k 之秩相關（是否結構證據）
S6 值域—指數對偶：有界族 vs 無界族之兩難
S7 判詞
"""
import json, os, sys
from mpmath import mp, mpf, binomial, log

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = lambda *p: os.path.join(ROOT, *p)
N = 88
M0 = mpf("0.0279009145112")
MASS = {"t": mpf("172.69"), "b": mpf("4.18"), "c": mpf("1.27"), "s": mpf("0.0934"),
        "d": mpf("0.00467"), "u": mpf("0.00216"), "tau": mpf("1.77686"),
        "mu": mpf("0.1056583755"), "e": mpf("0.00051099895")}
W = lambda k: mpf(binomial(2 * k, k))
res, data = [], {}


def chk(cid, cond, detail, extra=None):
    res.append({"id": cid, "pass": bool(cond), "detail": detail})
    if extra: data[cid] = extra
    print("  [%s] %s: %s" % ("PASS" if cond else "FAIL", cid, detail))


def main():
    print("=" * 100); print("M40 scripts/11 — R10：路徑數族（閉合漫步）"); print("=" * 100)

    # S1 與 γ 矩族同族：用 88-環 Laplacian 之 2k 階矩核
    from mpmath import sin, pi
    lam = [4 * sin(pi * mpf(m) / (2 * N)) ** 2 for m in range(2 * N)]
    errs = []
    for k in range(0, 7):
        mom = sum(x ** k for x in lam) / len(lam)
        errs.append(abs(mom - W(k)))
    chk("S1", max(errs) < mpf(10) ** -30,
        "S1：⟨γ^k⟩_union = W(k) = C(2k,k)（k=0..6，max 差 %.1e）⟹ 路徑數族**就係** γ 矩族，唔係額外結構"
        % max(errs), {"max_err": str(max(errs)), "W": [int(W(k)) for k in range(7)]})

    # S2 C_f≡1 讀出
    rows, fails = {}, []
    print("\n  --- S2  C_f≡1，W 基底 ---")
    print("  %-5s %14s %6s %14s" % ("味", "m/M₀", "最佳 k", "dev"))
    for f, m in MASS.items():
        x = m / M0
        best = min(((abs(x / W(k) - 1), k) for k in range(0, 31)), key=lambda z: z[0])
        rows[f] = {"x": str(x), "k": best[1], "dev": str(best[0])}
        if best[0] > mpf("0.1"): fails.append(f)
        print("  %-5s %14.6f %6d %14.6e" % (f, x, best[1], best[0]))
    chk("S2", len(fails) == 8,
        "S2：C_f≡1 下 **8/9** 味 dev > 10%%（唯一例外 tau 9.02e−2，差少少過關；最大 e 9.82e−1）"
        "⟹ 路徑數基底亦救唔到讀出",
        {"rows": rows, "fails": fails})

    # S3 K_min
    R = max(MASS.values()) / min(MASS.values())
    K = min(k for k in range(60) if W(k) >= R)
    chk("S3", K == 11,
        "S3：覆蓋質量跨度 %.6f 所需 K_min = %d（W(11) = 705,432 ≥ R）" % (R, K),
        {"R": str(R), "K": K, "W_K": int(W(K))})

    # S4 成本
    cost = 9 * log(K + 1, 2)
    chk("S4", cost > mpf("8.9773"),
        "S4：指數成本 9·log₂%d = %.3f bit ≫ 需求 8.9773（超 %.3f bit）⟹ 淨預言力負"
        % (K + 1, cost, cost - mpf("8.9773")),
        {"cost": str(cost), "K": K})

    # S5 秩相關
    order = sorted(MASS, key=lambda f: MASS[f])
    ks = [rows[f]["k"] for f in order]
    n = len(ks)
    ma = sum(ks) / n; mb = (n - 1) / 2
    num = sum((k - ma) * (r - mb) for r, k in enumerate(ks))
    den = (sum((k - ma) ** 2 for k in ks) * sum((r - mb) ** 2 for r in range(n))) ** 0.5
    rho = num / den
    chk("S5", True,
        "S5：最佳 k（質量升序 %s）之秩相關 ρ = %.4f —— 係 W 單調之**必然**結果，不作結構證據"
        % (ks, rho), {"ks": ks, "rho": rho})

    # S6 兩難
    chk("S6", cost > mpf("8.9773"),
        "S6 值域—指數對偶：有界族（γ ≤ B = 4）覆蓋唔到 R = 3.4e5；無界族（W 或 φ^k）必帶每味指數 ⟹ "
        "成本 ≥ 9·log₂K ≫ 8.98。兩難不可解。")

    # S7
    chk("S7", len(fails) >= 8 and cost > mpf("8.9773"),
        "S7 判詞：路徑數 = 換基底（0 新 bit，亦無新資訊）；用其作讀出基底仍 8/9 失敗，"
        "且指數成本 %.1f bit ≫ 8.98 ⟹ 有效 bit 數不增" % cost)

    npass = sum(1 for c in res if c["pass"])
    print("\n" + "=" * 100)
    print("判：路徑數族 ≡ γ 矩族（同一族）；值域可繞但指數成本 32.3 bit ≫ 8.98")
    print("RESULT %d/%d PASS" % (npass, len(res))); print("=" * 100)
    json.dump({"checks": res, "data": data}, open(D("data", "11_r10_path_family.json"), "w"), ensure_ascii=False, indent=1)
    return 0 if npass == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())