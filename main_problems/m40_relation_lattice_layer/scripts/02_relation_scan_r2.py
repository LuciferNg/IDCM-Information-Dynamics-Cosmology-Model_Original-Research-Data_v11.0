#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M40 scripts/02 — R2 輪：非 M₀ 型乘性關係族（跑前凍結見 docs/01_r2_prereg.md）

凍結族（docs/01 §二）：
  F1  x = φ^n,       n ∈ {−12…12}\\{0}          （24 成員）
  F2  x = γ_a/γ_b,   a,b ∈ 1..44, a≠b          （1892 成員）
  F3  x = n,         n ∈ 1..12                 （12 成員）
  禁族：F4 φ^n·γ_a/γ_b（兩自由 index）／F5 事後反推之 x

關係：m_i·m_j = C·m_k，C = M₀·x；(i,j,k) 全 ordered、互異 ⟹ 504 / 每個 x
  dev = |m_i m_j/(m_k C) − 1|，σ_rel = √(σ_i²+σ_j²+σ_k²)，z3 = dev/(3σ_rel)
  命中 ⟺ z3 ≤ 1
空模型：E = Σ min(1, 6σ_rel/L)，L = ln(r_max/r_min)（質量極值 × C 極值）
判（docs/01 §三，跑前寫死）：
  b1 命中伴 E > 0.01 ⟹ 彩票      b2 結構性 ⟺ 最佳 z3 ≤ 0.3      b3 b1∧b2 才做樣本外

附加診斷（docs/01 §四）：
  D1 單常數族 L 與 C 無關（C 抵銷）⟹ L0 = 3 ln(m_max/m_min)；E_single = Σ min(1, 6σ/L0)
  D2 指名關係成本地板 E_ind = 6σ/L0（單一 triple）⟹ 可驗指名關係數 = #{E_ind ≤ 0.01}
  D3 γ 恆等核（γ_44 = 4、γ_n + γ_{44−n} = 4、γ_1 = 4sin²(π/88)）

執行：/usr/bin/python3 scripts/02_relation_scan_r2.py
輸出：data/02_relation_scan_r2.json、logs/02.txt
"""
import itertools
import json
import math
import os
import random
import sys

import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

M0 = 0.0279009145112                      # GeV（M1 §八 T1 錨值；與 scripts/01 一致）
MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18, "t": 172.69,
        "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}

PHI = (1.0 + 5.0 ** 0.5) / 2.0
GAMMA = [4.0 * math.sin(math.pi * n / 88.0) ** 2 for n in range(1, 45)]   # γ_1..γ_44
E_GATE = 0.01
Z3_GATE = 0.3

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print("  [%s] %s: %s" % ("PASS" if cond else "FAIL", cid, detail))


def family_members():
    f1 = [("phi^%+d" % n, PHI ** n) for n in range(-12, 13) if n != 0]
    f2 = [("g%d/g%d" % (a, b), GAMMA[a - 1] / GAMMA[b - 1])
          for a in range(1, 45) for b in range(1, 45) if a != b]
    f3 = [("%d" % n, float(n)) for n in range(1, 13)]
    return {"F1_phi": f1, "F2_gamma_ratio": f2, "F3_integer": f3}


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 100)
    print("M40 scripts/02 — R2 輪：非 M₀ 型乘性關係族（凍結判準見 docs/01_r2_prereg.md）")
    print("=" * 100)
    print("M₀ = %.13f GeV ｜ 9 質量 ｜ 504 ordered triples / 每個 C" % M0)
    print("判準：命中 ⟺ z3 ≤ 1；b1 E > %.2f ⟹ 彩票；b2 結構性 ⟺ best z3 ≤ %.1f" % (E_GATE, Z3_GATE))

    # ---------- S1 輸入表與 scripts/01 一致性 ----------
    ref = json.load(open(os.path.join(DATA, "01_relation_scan.json"), encoding="utf-8"))
    same_m = all(abs(ref["MASS"][k] - MASS[k]) == 0.0 for k in MASS) and set(ref["MASS"]) == set(MASS)
    same_s = all(abs(ref["SIG"][k] - SIG[k]) == 0.0 for k in SIG) and set(ref["SIG"]) == set(SIG)
    chk("S1a", same_m and abs(ref["M0_GeV"] - M0) == 0.0, "質量表／M₀ 與 scripts/01 逐字相同")
    chk("S1b", same_s, "σ 表與 scripts/01 逐字相同")

    # ---------- D3 γ 恆等核 ----------
    g44 = GAMMA[43]
    dual_max = max(abs(GAMMA[n - 1] + GAMMA[44 - n - 1] - 4.0) for n in range(1, 44))
    g1 = GAMMA[0]
    g1_exact = float(4 * mp.sin(mp.pi / 88) ** 2)
    print("\n[D3] γ_n = 4sin²(πn/88)，n=1..44")
    print("  γ_44 = %.15f ｜ γ_1 = %.15f ｜ max|γ_n+γ_{44−n}−4| = %.3e" % (g44, g1, dual_max))
    chk("D3a", abs(g44 - 4.0) < 1e-14, "γ_44 = 4（Nyquist）")
    chk("D3b", dual_max < 1e-14, "對偶恆等 γ_n + γ_{44−n} = 4 全 n 成立（43/43）")
    chk("D3c", abs(g1 - g1_exact) < 1e-18, "γ_1 = 4sin²(π/88)（mpmath dps40 核）")

    # ---------- 共用：triples 與 R = m_i m_j / m_k 之極值 ----------
    trips = list(itertools.permutations(MASS, 3))
    chk("S2a", len(trips) == 504, "ordered triples = %d" % len(trips))
    ratio = []
    for i, j, k in trips:
        ratio.append(MASS[i] * MASS[j] / MASS[k])
    rmax, rmin = max(ratio), min(ratio)
    L0 = math.log(rmax / rmin)
    srt = sorted(MASS.values())
    mmin, m2p, mmax, m2 = srt[0], srt[1], srt[-1], srt[-2]
    L0_formula = math.log((mmax * m2 / mmin) / (mmin * m2p / mmax))
    print("\n[D1] 單常數族之 L：r = m_i m_j/(m_k C) ⟹ L0 = ln(r_max/r_min)")
    print("  ★ i≠j 之極值：r_max = m_max·m_2nd/m_min，r_min = m_min·m_2nd'/m_max")
    print("    （唔可以用 m_max²/m_min —— 嗰個容許 i = j，係 R1 舊版之寬鬆界）")
    print("  r_max = %.6f = %s·%s/%s ｜ r_min = %.3e = %s·%s/%s"
          % (rmax, [k for k, v in MASS.items() if v == mmax][0], [k for k, v in MASS.items() if v == m2][0],
             [k for k, v in MASS.items() if v == mmin][0], rmin,
             [k for k, v in MASS.items() if v == mmin][0], [k for k, v in MASS.items() if v == m2p][0],
             [k for k, v in MASS.items() if v == mmax][0]))
    print("  L0(暴力) = %.12f ｜ L0(公式) = %.12f ｜ 差 = %.2e"
          % (L0, L0_formula, abs(L0 - L0_formula)))
    chk("S5", abs(L0 - L0_formula) < 1e-12,
        "L0 = ln[(m_max·m_2nd/m_min)/(m_min·m_2nd'/m_max)]（i≠j 版）與暴力極值一致（差 %.2e）"
        % abs(L0 - L0_formula))

    sig_rel = {}
    for i, j, k in trips:
        sig_rel[(i, j, k)] = math.sqrt(SIG[i] ** 2 + SIG[j] ** 2 + SIG[k] ** 2)

    # ---------- D1 / D2 判準層成本 ----------
    E_single = sum(min(1.0, 6 * sig_rel[t] / L0) for t in trips)
    e_ind = sorted((6 * sig_rel[t] / L0, "%s*%s/%s" % t) for t in trips)
    n_verifiable = sum(1 for e, _ in e_ind if e <= E_GATE)
    print("\n[D1/D2] 單常數族／指名關係之 look-elsewhere 成本")
    print("  E_single（單一 C、掃 504 triples）= %.6f   ⟹ %s b1（門檻 %.2f）"
          % (E_single, "FAIL" if E_single > E_GATE else "PASS", E_GATE))
    print("  指名關係（單一 triple）E_ind：min = %.6f（%s）｜median = %.6f｜max = %.6f"
          % (e_ind[0][0], e_ind[0][1], e_ind[252][0], e_ind[-1][0]))
    print("  #可驗指名關係（E_ind ≤ %.2f）= %d / 504" % (E_GATE, n_verifiable))
    # R1 舊版以 i=j 容許之寬鬆界 L=ln(m_max³/m_min³) 計 E，低估 E；本輪以 i≠j 真界更正
    L_wide = 3.0 * math.log(mmax / mmin)
    E_single_wide = sum(min(1.0, 6 * sig_rel[t] / L_wide) for t in trips)
    print("  ★更正 R1 之 E：舊版用 L_wide = ln(m_max³/m_min³) = %.4f ⟹ E = %.4f；"
          % (L_wide, E_single_wide))
    print("    真界 L0 = %.4f ⟹ E = %.4f（E 隨 L 反比，舊值低估 %.1f%%；兩者皆 ≫ 門檻）"
          % (L0, E_single, 100 * (E_single / E_single_wide - 1)))
    chk("D1a", E_single > E_GATE,
        "單常數族 E_single = %.4f > %.2f ⟹ 任何掃描式命中皆彩票（判準層 no-go）" % (E_single, E_GATE))
    chk("D2a", n_verifiable == 504,
        "指名關係（單一 triple）全部 %d/504 個別可驗（max E_ind = %.5f ≤ %.2f）⟹ 可驗性只存在於指名形式"
        % (n_verifiable, e_ind[-1][0], E_GATE))

    # ---------- 三族掃描 ----------
    fam = family_members()
    expect = {"F1_phi": 504 * 24, "F2_gamma_ratio": 504 * 1892, "F3_integer": 504 * 12}
    results = {}
    for fname, members in fam.items():
        xs = [x for _, x in members]
        cmin, cmax = min(xs), max(xs)
        L = math.log((rmax / cmin) / (rmin / cmax))
        best = None
        n_hit = 0
        n_combo = 0
        top = []
        for xname, x in members:
            C = M0 * x
            for i, j, k in trips:
                r = MASS[i] * MASS[j] / (MASS[k] * C)
                dev = abs(r - 1.0)
                s = sig_rel[(i, j, k)]
                z3 = dev / (3 * s)
                n_combo += 1
                if z3 <= 1.0:
                    n_hit += 1
                if best is None or z3 < best["z3"]:
                    best = {"x": xname, "x_value": x, "i": i, "j": j, "k": k,
                            "r": r, "dev": dev, "sigma": s, "z3": z3}
                if len(top) < 5 or z3 < top[-1]["z3"]:
                    top.append({"x": xname, "i": i, "j": j, "k": k, "r": r, "dev": dev,
                                "sigma": s, "z3": z3})
                    top.sort(key=lambda t: t["z3"])
                    top = top[:5]
        E = n_combo * min(1.0, 6 * (sum(sig_rel[t] for t in trips) / len(trips)) / L)
        E_exact = n_combo * 0.0
        # 逐 combo 精算（σ 隨 triple 變，C 抵銷）
        E_exact = sum(min(1.0, 6 * sig_rel[t] / L) for _ in members for t in trips)
        results[fname] = {"members": len(members), "combos": n_combo, "L": L,
                          "E": E_exact, "E_mean_sigma": E, "n_hit_3sigma": n_hit,
                          "best": best, "top5": top}
        print("\n[%s] %d 個 x × 504 = %d combos ｜ L = %.4f" % (fname, len(members), n_combo, L))
        print("  3σ 命中 = %d ｜ E = %.4g  ｜ best = %s，%s*%s/%s：r = %.9f，dev = %.3e，z3 = %.4f"
              % (n_hit, E_exact, best["x"], best["i"], best["j"], best["k"],
                 best["r"], best["dev"], best["z3"]))
        chk("S2_%s" % fname, n_combo == expect[fname],
            "%s combos = %d（預期 %d）" % (fname, n_combo, expect[fname]))

    # ---------- S3 mpmath dps40 重算 best ----------
    dev_max = 0.0
    for fname, r_ in results.items():
        b = r_["best"]
        C = mp.mpf(M0) * mp.mpf(b["x_value"])
        rr = mp.mpf(MASS[b["i"]]) * mp.mpf(MASS[b["j"]]) / (mp.mpf(MASS[b["k"]]) * C)
        z3 = abs(rr - 1) / (3 * mp.sqrt(mp.mpf(SIG[b["i"]]) ** 2 + mp.mpf(SIG[b["j"]]) ** 2
                                        + mp.mpf(SIG[b["k"]]) ** 2))
        dev_max = max(dev_max, float(abs(z3 - mp.mpf(b["z3"]))))
    chk("S3", dev_max < 1e-12, "mpmath dps40 重算三族 best z3，與 float 最大差 = %.2e" % dev_max)

    # ---------- null MC（10⁷，核 E 公式）----------
    random.seed(20261205)
    mvals = list(MASS.values())
    names = list(MASS)
    NMC = 10_000_000
    hits = 0
    f1_members = [x for _, x in fam["F1_phi"]]
    for _ in range(NMC):
        i, j, k = random.sample(names, 3)
        r = MASS[i] * MASS[j] / (MASS[k] * M0 * random.choice(f1_members))
        if abs(r - 1.0) <= 3 * sig_rel[(i, j, k)]:
            hits += 1
    obs = hits / NMC
    exp = results["F1_phi"]["E"] / results["F1_phi"]["combos"]
    exp_hits = exp * results["F1_phi"]["combos"]
    ratio = obs / exp if exp else float("inf")
    scan_hits = results["F1_phi"]["n_hit_3sigma"]
    mc_hits_eq = obs * results["F1_phi"]["combos"]
    tol = 3.0 * math.sqrt(max(scan_hits, 1))
    print("\n[MC] null：隨機 triple × 隨機 φ 冪（10⁷ 抽）⟹ 換算成 F1 全掃（%d combos）"
          % results["F1_phi"]["combos"])
    print("  MC 換算命中 = %.1f ｜ F1 實掃命中 = %d ｜ 差 = %.1f（3σ 容差 %.1f）"
          % (mc_hits_eq, scan_hits, abs(mc_hits_eq - scan_hits), tol))
    print("  E 公式（解析下限）= %.1f ⟹ 解析 E 系統性低估（比值 %.2f）；F1 實掃／解析 = %.2f"
          % (exp_hits, ratio, scan_hits / exp_hits))
    chk("MC1", abs(mc_hits_eq - scan_hits) <= tol,
        "null MC 換算命中 %.1f ≈ F1 實掃 %d（3σ 內）⟹ F1 命中全部可由隨機解釋" % (mc_hits_eq, scan_hits))
    chk("MC2", all(results[f]["n_hit_3sigma"] >= results[f]["E"] for f in results),
        "三族實掃命中 ≥ 解析 E（E 係下限，非點估計）⟹ 用 E 判彩票屬保守方向")

    # ---------- 判 ----------
    print("\n" + "=" * 100)
    print("[判] b1 彩票閘 / b2 結構性閘（docs/01 §三，跑前寫死）")
    verdict_rows = []
    any_struct = False
    for fname, r_ in results.items():
        b1_ok = r_["E"] <= E_GATE          # 命中可作證據之必要條件
        b2_ok = r_["best"]["z3"] <= Z3_GATE
        any_struct = any_struct or (b1_ok and b2_ok)
        print("  %-16s best z3 = %7.4f（b2 %s）｜E = %9.3g（b1 %s）⟹ %s"
              % (fname, r_["best"]["z3"], "PASS" if b2_ok else "FAIL",
                 r_["E"], "PASS" if b1_ok else "FAIL",
                 "結構性命中" if (b1_ok and b2_ok) else "無效（b1/b2 至少一項不及）"))
        verdict_rows.append({"family": fname, "best_z3": r_["best"]["z3"], "E": r_["E"],
                             "b1_pass": b1_ok, "b2_pass": b2_ok})
    chk("R2b1", all(v["E"] > E_GATE for v in verdict_rows),
        "三族 E 全部 > %.2f ⟹ 任何命中皆彩票（b1 全 FAIL，即無族可作證據）" % E_GATE)
    chk("R2b2", all(v["b2_pass"] for v in verdict_rows),
        "★三族 best z3 全部 ≤ %.1f（%s）⟹ **b2 對掃描式零鑑別力**："
        "look-elsewhere 下必有假候選；只有 b1（E）能判生死"
        % (Z3_GATE, "、".join("%.4f" % v["best_z3"] for v in verdict_rows)))
    print("  綜合：三族 b2 全 PASS（假候選）＋ b1 全 FAIL ⟹ 三族皆彩票、無內容；")
    print("        判準層 E_single = %.4f > %.2f 同時封死任何掃描式形式（與族之選擇無關）"
          % (E_single, E_GATE))

    npass = sum(1 for c in checks if c["pass"])
    print("\n" + "=" * 100)
    print("RESULT %d/%d PASS" % (npass, len(checks)))
    print("=" * 100)

    json.dump({"script": "02_relation_scan_r2.py", "prereg": "docs/01_r2_prereg.md",
               "M0_GeV": M0, "MASS": MASS, "SIG": SIG,
               "gamma_convention": "gamma_n = 4 sin^2(pi n / 88), n=1..44",
               "families": {k: {kk: vv for kk, vv in v.items()} for k, v in results.items()},
               "criterion": {"E_gate": E_GATE, "z3_gate": Z3_GATE,
                             "E_single": E_single, "L0": L0,
                             "n_verifiable_named_relations": n_verifiable,
                             "E_ind_min": e_ind[0][0], "E_ind_median": e_ind[252][0],
                             "E_ind_max": e_ind[-1][0]},
               "null_mc": {"N": NMC, "observed_rate": obs, "expected_rate": exp, "ratio": ratio},
               "verdict": {"any_structural_hit": any_struct, "rows": verdict_rows,
                           "conclusion": "R2 輪：非 M₀ 型掃描式族無內容；E_single 判準層封死掃描形式"},
               "checks": checks, "n_pass": npass, "n_total": len(checks),
               "script_verdict": "PASS" if npass == len(checks) else "FAIL"},
              open(os.path.join(DATA, "02_relation_scan_r2.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("[OUT] data/02_relation_scan_r2.json")
    sys.exit(0 if npass == len(checks) else 1)


if __name__ == "__main__":
    main()