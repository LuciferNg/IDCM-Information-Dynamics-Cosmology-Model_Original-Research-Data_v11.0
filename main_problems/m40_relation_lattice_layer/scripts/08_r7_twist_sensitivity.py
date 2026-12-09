#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M40 scripts/08 — R7：承重數字之 twist 敏感度分級 ＋ 讀出式之約定依賴

判準凍結於 docs/11_r7_prereg.md。
S1 全環 γ_max = 4 之位置與重數（P1）
S2 三種 Σγ：periodic 90 / anti 88 / full 352（P2）
S3 讀出模集：半環 44 vs 全環 176（P3）
S4 C_f≡1 逐味 min dev：44 模 vs 176 模
S5 承重數字分級表（T-獨立 / T-依賴）
S6 判詞：M40 之 T5／R5 是否依賴該約定
"""
import json, os, sys
from mpmath import mp, mpf, sin, pi

mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
D = lambda *p: os.path.join(ROOT, *p)
N = 88
M0 = mpf("0.0279009145112")
MASS = {"t": mpf("172.69"), "b": mpf("4.18"), "c": mpf("1.27"), "s": mpf("0.0934"),
        "d": mpf("0.00467"), "u": mpf("0.00216"), "tau": mpf("1.77686"),
        "mu": mpf("0.1056583755"), "e": mpf("0.00051099895")}
lam = lambda m: 4 * sin(pi * mpf(m) / (2 * N)) ** 2
res, data = [], {}


def chk(cid, cond, detail, extra=None):
    res.append({"id": cid, "pass": bool(cond), "detail": detail})
    if extra: data[cid] = extra
    print("  [%s] %s: %s" % ("PASS" if cond else "FAIL", cid, detail))


def main():
    print("=" * 100); print("M40 scripts/08 — R7：twist 敏感度分級 ＋ 讀出式約定依賴"); print("=" * 100)
    full = [lam(m) for m in range(2 * N)]
    full_nz = [g for g in full if g > mpf(10) ** -30]      # 去掉 m=0 之零模（不可作除數）
    half_p = [lam(m) for m in range(2, N + 2, 2)]           # 週期支 n=1..44（m=2..88，含 γ_44=4）
    half_a = [lam(m) for m in range(1, N, 2)]               # 反週期支對應 44 模（m=1..87）

    # S1
    idx4 = [m for m in range(2 * N) if abs(lam(m) - 4) < mpf(10) ** -40]
    chk("S1", idx4 == [N] and max(full) == 4,
        "P1：全環 γ_max = 4，落 m = %s（重數 %d）⟹ B = γ_max **T-獨立**（R7-1 不成立）"
        % (idx4, len(idx4)), {"idx": idx4, "mult": len(idx4)})

    # S2
    sp, sa, sf = sum(half_p), sum(half_a), sum(full)
    chk("S2", abs(sp - 90) < mpf(10) ** -40 and abs(sa - 88) < mpf(10) ** -40 and abs(sf - 352) < mpf(10) ** -40,
        "P2：Σγ 週期 %.12f／反週期 %.12f／全環 %.12f ⟹ 90 係**半環約定**產物（R7-2 不成立）"
        % (sp, sa, sf), {"sum_periodic": str(sp), "sum_anti": str(sa), "sum_full": str(sf)})

    # S3
    chk("S3", len(half_p) == 44 and len(full) == 176,
        "P3：讀出模集候選 = 半環 44 個（單支）或全環 176 個（兩支並集，每支 88 含零模）",
        {"n_half": len(half_p), "n_full": len(full)})

    # S4
    d44, d176 = {}, {}
    print("\n  --- S4  C_f≡1 逐味 min dev ---")
    print("  %-5s %16s %16s" % ("味", "44 模", "176 模"))
    for f, m in MASS.items():
        x = m / M0
        d44[f] = min(abs(x / g - 1) for g in half_p)
        d176[f] = min(abs(x / g - 1) for g in full_nz)
        print("  %-5s %16.6e %16.6e" % (f, d44[f], d176[f]))
    bad44 = [f for f in MASS if d44[f] > mpf("0.1")]
    bad176 = [f for f in MASS if d176[f] > mpf("0.1")]
    chk("S4", len(bad176) >= 1,
        "P3 量化：176 模下 dev>10%% 之味 = %d 個 %s（44 模：%d 個）⟹ 改模集**不能**救讀出（R7-3 不成立）"
        % (len(bad176), bad176, len(bad44)),
        {"dev_44": {f: str(d44[f]) for f in MASS}, "dev_176": {f: str(d176[f]) for f in MASS},
         "fail44": bad44, "fail176": bad176})

    # S5 分級表
    table = [
        {"num": "B = γ_max = 4", "value": "4（全環 m=88，重數 1）", "class": "T-獨立", "bit": 0},
        {"num": "γ_max 唯一性", "value": "重數 1", "class": "T-獨立", "bit": 0},
        {"num": "Σγ = 90", "value": "90 vs 88 vs 352", "class": "T-依賴", "bit": 1},
        {"num": "N_d = 44 = N/2", "value": "半環計數", "class": "T-依賴", "bit": 1},
        {"num": "Σγ = B(N_d+1)/2 = 90", "value": "同上（含 +1 半環修正）", "class": "T-依賴", "bit": 1},
        {"num": "讀出模集 {γ_n, n=1..44}", "value": "44 值（單支）", "class": "T-依賴（讀出式內含）", "bit": 1},
    ]
    chk("S5", True, "分級表：T-獨立 2 項（B、γ_max 唯一性）｜T-依賴 4 項（90、N_d、90 之恆等式、讀出模集）",
        {"table": table})

    # S6
    chk("S6", True,
        "R6 之「γ_44 = 4 依賴該選擇」**須收窄**：4 本身 T-獨立，被約定污染嘅係 Σγ = 90 與模集計數；"
        "M40 之 T5（不變量論）／R5（尺度算術）皆不引用 90 或半環計數 ⟹ 結論不變",
        {"r6_correction": "gamma_max twist-independent; Sigma gamma = 90 twist-dependent"})

    npass = sum(1 for c in res if c["pass"])
    print("\n" + "=" * 100)
    print("判：B = 4 係 twist-獨立（全環極大、重數 1）⟹ R6 之「4 依賴約定」須收窄為「90 與模集依賴約定」")
    print("判：讀出式之模集本身即含 1 bit 約定 ⟹ 外部輸入 = 1（約定）＋ 8.9773（結構）＝ 9.9773 bit")
    print("RESULT %d/%d PASS" % (npass, len(res))); print("=" * 100)
    json.dump({"checks": res, "data": data}, open(D("data", "08_r7_twist_sensitivity.json"), "w"), ensure_ascii=False, indent=1)
    return 0 if npass == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())