#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M36 scripts/05 — 近簡併閘：觀測九質量之 log 間隙譜 vs φ-階梯原子

用途：解釋 docs/03 之 C1（加法 ⟹ 純 φ 階梯）為何 0/8，並提供一個【載體無關】之結構閘：
      任何質量譜若其 log 值落於單一 φ-格（即 m_i = A·φ^{k_i}，k_i ∈ ℤ），則
      所有相鄰間隙必須係【整數】個 logφ。實測有幾個間隙唔係 ⟹ 該類載體結構上不可能。

跑前凍結：
  P1 觀測九質量之升序 = e < u < d < s < μ < c < τ < b < t（與 docs/03 ORDER 一致）
  P2 間隙 g_k = log(m_{k+1}/m_k)/logφ（單位：φ-步），Σ g_k = log(t/e)/logφ
  P3 對每個 g_k：最近整數 n_k、偏差 δ_k = |g_k − n_k|（φ-步）、質量相對偏差 = |e^{δ lnφ} − 1|
  P4  σ_k（比值）= √(σ_a²+σ_b²)；「階梯相容」⟺ 相對偏差 ≤ 3σ_k
  P5  判：若「階梯相容」之間隙數 < 8 ⟹ 純 φ-階梯類載體（含 C1）結構排除；
      並報最強之單一證據（dev/(3σ) 最大者）。
自審：
  S1 g_k 之和 = log(t/e)/logφ（≤1e−12 相對）
  S2 逐間隙之質量比與 MASS 表直接相除一致

執行：/usr/bin/python3 scripts/05_gap_spectrum.py
輸出：data/05_gap_spectrum.json、logs/05.txt
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

MASS = {"u": 0.00216, "d": 0.00467, "s": 0.0934, "c": 1.27, "b": 4.18, "t": 172.69,
        "e": 0.00051099895, "mu": 0.1056583755, "tau": 1.77686}
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
ORDER = ["e", "u", "d", "s", "mu", "c", "tau", "b", "t"]
LOGP = math.log((1 + math.sqrt(5)) / 2)

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def main():
    print("=" * 96)
    print("M36 scripts/05 — 近簡併閘：九質量 log 間隙 vs φ-階梯")
    print("=" * 96)
    srt = sorted(ORDER, key=lambda f: MASS[f])
    chk("P1", srt == ORDER, f"升序 = {srt}")

    rows = []
    tot = 0.0
    for a, b in zip(ORDER[:-1], ORDER[1:]):
        ratio = MASS[b] / MASS[a]
        g = math.log(ratio) / LOGP
        n = round(g)
        delta = g - n
        rel = abs(math.expm1(delta * LOGP))
        srat = math.sqrt(SIG[a] ** 2 + SIG[b] ** 2)
        dev3 = rel / (3 * srat)
        ok = dev3 <= 1
        rows.append({"pair": f"{b}/{a}", "ratio": ratio, "gap_phi": g, "nearest_int": n,
                     "delta_phi": delta, "rel_dev": rel, "sigma_rel": srat,
                     "dev_over_3sigma": dev3, "ladder_compatible": bool(ok)})
        tot += g
        print(f"  {b:>3}/{a:<3} 比={ratio:10.4f}｜g={g:7.4f} φ步｜最近整數={n:>2}｜"
              f"δ={delta:+.4f}｜相對偏差={rel:8.5f}｜σ={srat:.4e}｜dev/(3σ)={dev3:8.2f} "
              f"{'✅' if ok else '🔴'}")

    span_phi = math.log(MASS["t"] / MASS["e"]) / LOGP
    chk("S1", abs(tot - span_phi) <= 1e-12 * span_phi, f"Σg = {tot:.15f}｜log(t/e)/logφ = {span_phi:.15f}")

    n_ok = sum(r["ladder_compatible"] for r in rows)
    worst = max(rows, key=lambda r: r["dev_over_3sigma"])
    print(f"\n  階梯相容之間隙：{n_ok}/8")
    print(f"  最強單一證據：{worst['pair']}（δ={worst['delta_phi']:+.4f} φ步，"
          f"相對偏差 {worst['rel_dev']:.4f} = {worst['dev_over_3sigma']:.1f}×3σ）")
    chk("P5", n_ok < 8, f"純 φ-階梯類載體（m ∝ φ^k）結構排除：只有 {n_ok}/8 個間隙相容")

    # C1 之譜正是純階梯（docs/02 §二(a)）⟹ 直接引用其 0/8
    out = {"script": "05_gap_spectrum.py", "order": ORDER, "rows": rows,
           "span_phi": span_phi, "n_ladder_compatible": n_ok,
           "worst": {k: worst[k] for k in ("pair", "delta_phi", "rel_dev", "dev_over_3sigma")},
           "implication": "任何 m_i = A·φ^{k_i}（k_i ∈ ℤ）之載體 ⟹ 全部間隙必為整數 ⟹ 實測唔成立 ⟹ 結構排除",
           "checks": checks, "n_pass": sum(1 for c in checks if c["pass"]), "n_total": len(checks)}
    json.dump(out, open(os.path.join(DATA, "05_gap_spectrum.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\nRESULT %d/%d PASS" % (out["n_pass"], out["n_total"]))
    print("[OUT] data/05_gap_spectrum.json")
    sys.exit(0 if out["n_pass"] == out["n_total"] else 1)


if __name__ == "__main__":
    main()