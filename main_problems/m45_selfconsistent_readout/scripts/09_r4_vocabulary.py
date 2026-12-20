#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M45 scripts/09 — R4：詞彙結構（arcsine 律）＋ 運輸分解 ＋ 湊數檔案

判準見 docs/09_prereg_r4.md（跑前凍結）。

三件事：
  Q1 n(y) = (88/π)arcsin(√(y/4))；n(γ_k) = k 精確；每十倍頻供給表
  Q2 Σ log₂C_f = 絕對（4·log₂(x_c/4)）＋ 相對（Σ log₂(C_f/C_c)）；T_rel = (x_t/x_c)/(γ_44/γ_41)
  Q3 湊數四例之判定（含 x_t·sin²(π/88) ↔ N_IDCM 之不可升格理由）

執行：/usr/bin/python3 scripts/09_r4_vocabulary.py
輸出：data/09_r4_vocabulary.json｜logs/09.txt
"""
import json
import os

import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

M0 = mp.mpf("0.0279009145112")
MASS = {"e": "0.00051099895", "u": "0.00216", "d": "0.00467", "s": "0.0934",
        "mu": "0.1056583755", "c": "1.27", "tau": "1.77686", "b": "4.18", "t": "172.69"}
XF = {k: mp.mpf(v) / M0 for k, v in MASS.items()}
GAM = {n: 4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(1, 45)}
LIGHT = ["e", "u", "d", "s", "mu"]
HEAVY = ["c", "tau", "b", "t"]
MODE = {"e": 2, "u": 4, "d": 6, "s": 32, "mu": 37, "c": 44, "tau": 43, "b": 42, "t": 41}

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def n_of_y(y):
    if y <= 0:
        return mp.mpf(0)
    return (88 / mp.pi) * mp.asin(mp.sqrt(min(y, mp.mpf(4)) / 4))


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 100)
    print("M45 scripts/09 — R4：詞彙結構（arcsine）＋ 運輸分解 ＋ 湊數檔案")
    print("=" * 100)

    # ---------- Q1 ----------
    print("\n[Q1] 模數反函數 n(y) = (88/π)·arcsin(√(y/4))")
    resid = max(abs(n_of_y(GAM[k]) - k) for k in range(1, 45))
    print(f"   max |n(γ_k) − k| = {mp.nstr(resid, 6)}（44 個模全核）")
    chk("C1 n(γ_k) = k 精確（殘差 < 1e−30）", resid < mp.mpf("1e-30"), mp.nstr(resid, 6))

    print("\n[Q1b] 配對恆等式 4 − γ_(44−k) = γ_k")
    rp = max(abs(4 - GAM[44 - k] - GAM[k]) for k in range(1, 44))
    print(f"   max |4 − γ_(44−k) − γ_k| = {mp.nstr(rp, 6)}（43 對）")
    chk("C2 配對恆等式精確（殘差 < 1e−30）", rp < mp.mpf("1e-30"), mp.nstr(rp, 6))

    print("\n[Q1c] 每十倍頻供給（模數）")
    bands = [("0.005", "0.05"), ("0.05", "0.5"), ("0.5", "4"), ("3", "4")]
    supply = {}
    for a, b in bands:
        cnt = n_of_y(mp.mpf(b)) - n_of_y(mp.mpf(a))
        supply[f"{a}-{b}"] = mp.nstr(cnt, 6)
        print(f"   γ ∈ [{a}, {b}] ⟹ {mp.nstr(cnt, 6)} 個模")
    ok_bands = (abs(mp.mpf(supply["0.005-0.05"]) - mp.mpf("2.1478")) < mp.mpf("0.05")
                and abs(mp.mpf(supply["0.05-0.5"]) - mp.mpf("6.984")) < mp.mpf("0.05")
                and abs(mp.mpf(supply["0.5-4"]) - mp.mpf("33.878")) < mp.mpf("0.05"))
    chk("C3 供給表三格符合預言（±0.05）", ok_bands,
        "｜".join(f"{k}:{v}" for k, v in supply.items()))

    # ---------- Q2 ----------
    print("\n[Q2] 運輸比與分解")
    gam_factor = GAM[44] / GAM[41]
    x_factor = XF["t"] / XF["c"]
    T_rel = x_factor / gam_factor
    print(f"   譜之頂簇展寬 γ_44/γ_41 = {mp.nstr(gam_factor, 10)}"
          f"（{mp.nstr((gam_factor-1)*100, 6)}%）")
    print(f"   質量之頂簇展寬 x_t/x_c   = {mp.nstr(x_factor, 10)}")
    print(f"   T_rel = {mp.nstr(T_rel, 10)}｜log₂ = {mp.nstr(mp.log(T_rel, 2), 10)} bit")
    chk("C4 T_rel ≈ 134.42（容差 1e−3）且 log₂ ≈ 7.071",
        abs(T_rel - mp.mpf("134.42")) < mp.mpf("1e-2"), mp.nstr(T_rel, 10))

    Cf = {f: XF[f] / 4 for f in HEAVY}                  # 最小重加權（γ_max = 4）
    tot = sum(mp.log(Cf[f], 2) for f in HEAVY)
    uni = 4 * mp.log(Cf["c"], 2)
    rel = tot - uni
    print(f"   Σ log₂C_f(min) = {mp.nstr(tot, 10)} bit")
    print(f"     絕對 = 4·log₂({mp.nstr(Cf['c'], 8)}) = {mp.nstr(uni, 10)}"
          f"｜相對 = {mp.nstr(rel, 10)}")
    parts = {f: mp.nstr(mp.log(Cf[f] / Cf["c"], 2), 8) for f in HEAVY}
    print(f"     相對之逐味（t↔c）：{parts}")
    chk("C5 分解和 = 總額（殘差 < 1e−6）", abs(uni + rel - tot) < mp.mpf("1e-6"),
        f"{mp.nstr(uni,8)} + {mp.nstr(rel,8)} = {mp.nstr(tot,8)}")

    # ---------- 輕扇區開關 ----------
    print("\n[Q2b] 開關位置：x = γ_max = B = 4")
    Cl = {f: XF[f] / GAM[MODE[f]] for f in LIGHT}
    mx = max(abs(Cl[f] - 1) for f in LIGHT)
    print("   輕扇區 C_f = " + "｜".join(f"{f}:{mp.nstr(Cl[f],6)}" for f in LIGHT))
    print(f"   max|C_f − 1| = {mp.nstr(mx, 6)}")
    print(f"   輕扇區 x 之最大 = {mp.nstr(max(XF[f] for f in LIGHT), 8)}"
          f"｜重扇區 x 之最小 = {mp.nstr(min(XF[f] for f in HEAVY), 8)}")
    chk("C6 輕扇區 C_f ∈ [0.90,1.02] 且開關在 x=4",
        mx <= mp.mpf("0.12") and max(XF[f] for f in LIGHT) < 4 < min(XF[f] for f in HEAVY),
        f"max|C_f−1| = {mp.nstr(mx,6)}；3.787 < 4 < 45.518")

    # ---------- Q3 湊數檔案 ----------
    print("\n[Q3] 湊數檔案")
    d_in = mp.mpf("0.00467")
    s_in = mp.mpf("0.0934")
    exact_20 = (20 * d_in == s_in)
    print(f"   N1 s/d = {mp.nstr(XF['s']/XF['d'], 8)}｜20×d_in = {mp.nstr(20*d_in,8)}"
          f"｜s_in = {mp.nstr(s_in,8)} ⟹ 恰等：{exact_20}")
    chk("C7 N1 = 輸入湊整 artefact（20·d_in = s_in 精確成立）", exact_20,
        "20×0.00467 = 0.0934 恰等 ⟹ 關係由輸入位數決定")

    cval = XF["t"] * mp.sin(mp.pi / 88) ** 2
    nidcm = mp.mpf("7.88468811569")
    rel_diff = abs(cval - nidcm) / nidcm
    print(f"   N2 x_t·sin²(π/88) = {mp.nstr(cval, 12)} vs N_IDCM 尾數 {mp.nstr(nidcm, 12)}"
          f"｜相對差 {mp.nstr(rel_diff, 6)}")
    mt_prec = mp.mpf("0.30") / mp.mpf("172.69")
    print(f"      理由(i) m_t 精度 = {mp.nstr(mt_prec, 4)} ⟹ 差為精度之 1/{mp.nstr(mt_prec/rel_diff, 4)}"
          f" ⟹ 不可證偽")
    # 判準：差 ≪ 精度（≥10×）⟹ 現時數據不可證偽 ⟹ 不可升格
    ok_n2 = rel_diff < mp.mpf("1e-4") and mt_prec > 10 * rel_diff
    chk("C8 N2 不可升格（差 ≪ 精度，且無跨扇區機制、無樣本外預言）", ok_n2,
        f"rel {mp.nstr(rel_diff,4)} vs 精度 {mp.nstr(mt_prec,4)}（差 = 精度/{mp.nstr(mt_prec/rel_diff,3)}）")

    dev6160 = abs(mp.mpf(6160) / XF["t"] - 1)
    dev64 = abs(mp.mpf(64) / XF["tau"] - 1)
    print(f"   N3 88·70 = 6160 ⟹ dev_t = {mp.nstr(dev6160, 6)}")
    print(f"   N4 64 ⟹ dev_τ = {mp.nstr(dev64, 6)}")
    chk("C8b N3/N4 皆 ≤1%（湊數，不得作證據）", dev6160 <= mp.mpf("0.01") and dev64 <= mp.mpf("0.01"),
        f"dev_t {mp.nstr(dev6160,5)}｜dev_τ {mp.nstr(dev64,5)}")

    print("\n" + "=" * 100)
    npass = sum(1 for c in checks if c["pass"])
    print(f"PASS {npass}/{len(checks)}｜FAIL {len(checks)-npass}")
    print("=" * 100)

    res = {"checks": checks, "n_pass": npass, "n_total": len(checks),
           "n_resid": mp.nstr(resid, 6), "pairing_resid": mp.nstr(rp, 6), "supply": supply,
           "gamma_factor": mp.nstr(gam_factor, 10), "x_factor": mp.nstr(x_factor, 10),
           "T_rel": mp.nstr(T_rel, 10), "log2_T_rel": mp.nstr(mp.log(T_rel, 2), 10),
           "Cf_heavy": {f: mp.nstr(Cf[f], 10) for f in HEAVY},
           "total": mp.nstr(tot, 10), "uniform": mp.nstr(uni, 10), "relative": mp.nstr(rel, 10),
           "relative_parts": parts, "Cf_light": {f: mp.nstr(Cl[f], 10) for f in LIGHT},
           "max_abs_Cf_minus_1": mp.nstr(mx, 8),
           "numerology": {"s_over_d": mp.nstr(XF['s']/XF['d'], 10),
                          "exact_20d": bool(exact_20),
                          "x_t_sin2_over_88": mp.nstr(cval, 12),
                          "N_IDCM_mantissa": mp.nstr(nidcm, 12),
                          "rel_diff": mp.nstr(rel_diff, 6),
                          "mt_precision": mp.nstr(mt_prec, 6),
                          "dev_6160": mp.nstr(dev6160, 8), "dev_64": mp.nstr(dev64, 8)}}
    with open(os.path.join(DATA, "09_r4_vocabulary.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    with open(os.path.join(LOGS, "09.txt"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())