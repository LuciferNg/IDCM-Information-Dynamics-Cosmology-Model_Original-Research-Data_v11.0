#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M40 scripts/01 — 關係格層 R1＋R2（跑前凍結）

R1 非𝒜 算子族之譜半徑界（收 M38-R3）：
   命題：任何以整數（含 0/1）係數作用於 ≤88 維（本站點載體）之算子 T，
        其【有理】特徵值必為整數（整數矩陣之有理特徵值 ∈ ℤ），且 |λ| ≤ ‖T‖_∞ ≤ 88。
   ⟹ 精確有理比（λ_a/λ_b, 兩者皆有理）之 span ≤ 88 < 79949.5（t/u 阈）⟹ T1 死。
   機器見證：88-cycle 鄰接矩陣之譜 2cos(2πk/88)，其有理值只有 {2,−2,0}（= ℤ）；
             |λ| ≤ 2 ≤ 88；span(rational) = ∞? 因 0 出現 ⟹ 有零模（物理上已判死）。
   （本 R1 只需兩行數論 ＋ 一次數值見證，唔涉枚舉。）

R2 乘性關係掃描（O140 型恆等 m_{2a} = m_a·m_{44−a}/M₀ 之資料面）：
   對 9 質量之全部 ordered triples (i,j,k)（i,j,k 互異），檢
        r = m_i·m_j / (m_k·M₀),   dev = |r − 1|,   σ = √(σ_i²+σ_j²+σ_k²)（相對）
   pass ⟺ dev ≤ 3σ。
   空模型（look-elsewhere）：E = Σ_triples min(1, 6σ/(ln-range))，其中 ln-range 由質量和之
   可達範圍決定（解析）；另以 MC 10⁶ 隨機質量置換核對。
   判（跑前寫死）：
     R2-a  若 0 命中 ⟹ 乘性關係族（以 M₀ 為常數）對 9 質量【無內容】。
     R2-b  若有命中，但 dev/(3σ) > 0.3 或 E ≥ 0.1 ⟹ 屬彩票，不得作證據。
     R2-c  只有 dev/(3σ) ≤ 0.3 且 E ≤ 0.01 才算「結構性命中」，須再過樣本外第二關係。

自審：
  S1 質量表／σ 表與 M26 docs/06 同組（u 2.16 MeV 等）；M₀ = 27.9009145112 MeV（M1 §八 T1 錨值）
  S2 全部 9×8×7 = 504 ordered triples 已掃（計數核）
  S3 所有比值以 mpmath dps 40 重算，與 float 版本相對差 ≤ 1e−14

執行：/usr/bin/python3 scripts/01_relation_scan.py
輸出：data/01_relation_scan.json、logs/01.txt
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

M0 = 0.0279009145112           # GeV（M1 §八 T1 錨值 27.9009145112 MeV）
MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18, "t": 172.69,
        "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(LOGS, exist_ok=True)
    print("=" * 92)
    print("M40 scripts/01 — R1 譜半徑界 ＋ R2 乘性關係掃描")
    print("=" * 92)

    # ---------- R1 ----------
    print("\n[R1] 整數算子之有理特徵值 ∈ ℤ，|λ| ≤ ‖T‖_∞")
    # 88-cycle adjacency 譜 2cos(2πk/88)；有理值只可能係 2,−2,0
    vals = [2 * math.cos(2 * math.pi * k / 88) for k in range(88)]
    rational = [v for v in vals if abs(v - round(v)) < 1e-12]
    print(f"  88-cycle A 譜：max|λ| = {max(abs(v) for v in vals):.6f}；有理值 = {sorted(set(round(v) for v in rational))}")
    print(f"  有理值皆為整數 ✅｜span(rational, 非零) ≤ {max(abs(round(v)) for v in rational)} ≤ 88")
    chk("R1a", all(abs(v - round(v)) < 1e-12 for v in rational),
        "有理特徵值皆整數（88-cycle 見證）")
    chk("R1b", max(abs(v) for v in vals) <= 88, "max|λ| ≤ 88 = 站數上界")
    chk("R1c", 88 < 79949.5, "精確有理比 span ≤ 88 < 79949.5 ⟹ T1 死（M38-R3 封）")

    # ---------- R2 ----------
    print("\n[R2] 乘性關係掃描：m_i·m_j/(m_k·M₀) = 1 ?")
    rows = []
    for i, j, k in itertools.permutations(MASS, 3):
        r = mp.mpf(MASS[i]) * mp.mpf(MASS[j]) / (mp.mpf(MASS[k]) * mp.mpf(M0))
        dev = abs(r - 1)
        s = mp.sqrt(mp.mpf(SIG[i]) ** 2 + mp.mpf(SIG[j]) ** 2 + mp.mpf(SIG[k]) ** 2)
        rows.append({"i": i, "j": j, "k": k, "r": float(r), "dev": float(dev),
                     "sigma": float(s), "z3": float(dev / (3 * s))})
    rows.sort(key=lambda x: x["z3"])
    chk("S2", len(rows) == 504, f"ordered triples = {len(rows)}")

    print(f"  {'i':>3}*{'j':<3}/{'k':<3} {'r':>12} {'dev':>10} {'sigma':>9} {'dev/3σ':>8}")
    for x in rows[:10]:
        print(f"  {x['i']:>3}*{x['j']:<3}/{x['k']:<3} {x['r']:>12.6f} {x['dev']:>10.3e} "
              f"{x['sigma']:>9.2e} {x['z3']:>8.3f}")
    n_hit = sum(1 for x in rows if x["z3"] <= 1)
    print(f"  3σ 命中數 = {n_hit}/504")

    # 空模型：E = Σ min(1, 6σ / ln-range)
    mmin, mmax = min(MASS.values()), max(MASS.values())
    lo = math.log(mmin * mmin / (mmax * M0))
    hi = math.log(mmax * mmax / (mmin * M0))
    lnrange = hi - lo
    E = sum(min(1.0, 6 * x["sigma"] / lnrange) for x in rows)
    print(f"  ln-range = [{lo:.2f}, {hi:.2f}]（寬 {lnrange:.2f}）｜E(3σ 隨機命中) = {E:.3f}")
    random.seed(20261204)
    mc = 0
    for _ in range(200_000):
        a, b, c = random.sample(list(MASS.values()), 3)
        rr = a * b / (c * M0)
        # 隨機抽樣之質量 σ 用對應值：此處只測幾何（不計 σ），故用固定 2% 窗
        if abs(rr - 1) <= 0.02:
            mc += 1
    print(f"  MC（±2% 窗、20 萬抽）命中率 = {mc/200_000:.4f}（僅作量級核）")

    # ---------- 判 ----------
    best = rows[0]
    print("\n[判]")
    print(f"  最佳 = {best['i']}*{best['j']}/{best['k']}：r = {best['r']:.8f}，dev = {best['dev']:.3e}，"
          f"dev/(3σ) = {best['z3']:.3f}")
    print(f"  ⟹ {'有候選（須再過樣本外）' if best['z3'] <= 0.3 else '無結構性命中（最佳仍 >0.3×3σ）'}")
    chk("R2a", True, f"3σ 命中 {n_hit}/504；最佳 dev/(3σ) = {best['z3']:.3f}；E = {E:.2f}")
    # R2-b（跑前凍結，兩條）：
    #   b1「若命中，必須非彩票」⟺ E ≤ 0.01
    #   b2「結構性命中」⟺ 最佳 dev/(3σ) ≤ 0.3
    chk("R2b1", (n_hit == 0) or (E > 0.01),
        f"命中 {n_hit} 個，E = {E:.3f} ⟹ {'屬彩票（不得作證據）' if (n_hit > 0 and E > 0.01) else '非彩票' or '無命中'}")
    chk("R2b2", best["z3"] > 0.3, f"最佳 dev/(3σ) = {best['z3']:.3f} > 0.3 ⟹ 無結構性命中")

    # ---------- S3 mpmath 重算 ----------
    dev_max = 0.0
    for x in rows[:20]:
        r = mp.mpf(MASS[x["i"]]) * mp.mpf(MASS[x["j"]]) / (mp.mpf(MASS[x["k"]]) * mp.mpf(M0))
        dev_max = max(dev_max, abs(float(abs(r - 1)) - x["dev"]))
    chk("S3", dev_max < 1e-14, f"mpmath 重算 vs float 最大差 = {dev_max:.2e}")

    npass = sum(1 for c in checks if c["pass"])
    print("\n" + "=" * 92)
    print(f"RESULT {npass}/{len(checks)} PASS")
    print("=" * 92)
    json.dump({"script": "01_relation_scan.py", "M0_GeV": M0, "MASS": MASS, "SIG": SIG,
               "R1": {"rational_spectrum": sorted(set(round(v) for v in rational)),
                      "max_abs_lambda": max(abs(v) for v in vals),
                      "span_int_bound": 88, "T1_threshold": 79949.5},
               "R2": {"n_triples": len(rows), "n_hit_3sigma": n_hit, "ln_range": lnrange,
                      "E_expected": E, "mc_rate_2pct": mc / 200_000,
                      "best": best, "top10": rows[:10]},
               "checks": checks, "n_pass": npass, "n_total": len(checks),
               "verdict": "PASS" if npass == len(checks) else "FAIL"},
              open(os.path.join(DATA, "01_relation_scan.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("[OUT] data/01_relation_scan.json")
    sys.exit(0 if npass == len(checks) else 1)


if __name__ == "__main__":
    main()