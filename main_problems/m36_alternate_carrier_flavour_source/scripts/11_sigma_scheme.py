#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M36 scripts/11 — MQ3：近簡併閘之 σ 口徑依賴（PDG-lattice 1σ vs scheme-inclusive σ）

背景：docs/05 之閘用 u,d,s 之「lattice-flavoured」誤差（u 0.07、d 0.07、s 0.8 MeV，÷1.645 得 1σ），
      得 b/τ = 35.3×3σ、只 1/8 間隙相容。MQ3 問：若改用 PDG 引用之【含 scheme 展開】誤差
      （u ±0.49、d ±0.48、s ±8.6、c ±0.011、b ±0.020、t ±0.30 MeV），此閘是否仍成立？

跑前凍結（判準）：
  P1  兩套 σ 下之升序皆為 e<u<d<s<μ<c<τ<b<t
  P2  g_k、δ_k 與 σ 無關（只由質量值決定）⟹ 兩套之 g、δ 逐位相同
  P3  口徑 A（frozen，scripts/05）：u 0.07／d 0.07／s 0.8 MeV ÷1.645；c 0.0028／b 0.004／t 0.30
  P4  口徑 B（scheme-inclusive）：u 0.49／d 0.48／s 8.6／c 0.011／b 0.020／t 0.30 MeV（直取 1σ）
  P5  判：分別報 n_ok(A)、n_ok(B) 與最強證據；若 n_ok(B) 顯著上升 ⟹ 閘屬【口徑依賴】
自審：
  S1  兩套之 g_k 完全相同（Δ ≤ 1e−15）
  S2  口徑 A 之結果與 data/05_gap_spectrum.json 逐項相符（回歸核）
執行：/usr/bin/python3 scripts/11_sigma_scheme.py
輸出：data/11_sigma_scheme.json、logs/11.txt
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
ORDER = ["e", "u", "d", "s", "mu", "c", "tau", "b", "t"]
LOGP = math.log((1 + math.sqrt(5)) / 2)

# 口徑 A：frozen（scripts/05）
SIG_A = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
         "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
         "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}
# 口徑 B：scheme-inclusive（PDG 引用之上側 scheme 展開；直取 1σ）
SIG_B = {"u": 0.49 / 2.16, "d": 0.48 / 4.70, "s": 8.6 / 93.5,
         "c": 0.011 / 1.2730, "b": 0.020 / 4.183, "t": 0.30 / 172.69,
         "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


def scan(SIG):
    rows = []
    for a, b in zip(ORDER[:-1], ORDER[1:]):
        ratio = MASS[b] / MASS[a]
        g = math.log(ratio) / LOGP
        n = round(g)
        delta = g - n
        rel = abs(math.expm1(delta * LOGP))
        srat = math.sqrt(SIG[a] ** 2 + SIG[b] ** 2)
        dev3 = rel / (3 * srat)
        rows.append({"pair": f"{b}/{a}", "gap_phi": g, "delta_phi": delta, "rel_dev": rel,
                     "sigma_rel": srat, "dev_over_3sigma": dev3, "ok": bool(dev3 <= 1)})
    return rows


def main():
    print("=" * 100)
    print("M36 scripts/11 — MQ3：近簡併閘之 σ 口徑依賴")
    print("=" * 100)
    chk("P1", sorted(ORDER, key=lambda f: MASS[f]) == ORDER, f"升序 = {ORDER}")

    A, B = scan(SIG_A), scan(SIG_B)
    dmax = max(abs(x["gap_phi"] - y["gap_phi"]) for x, y in zip(A, B))
    chk("S1", dmax <= 1e-15, f"兩套 g_k 差最大 = {dmax:.2e}（σ 不影響間隙）")

    print(f"\n  {'間隙':>8} {'δ(φ步)':>9} {'相對偏差':>10} {'A: dev/3σ':>11} {'B: dev/3σ':>11}")
    for x, y in zip(A, B):
        print(f"  {x['pair']:>8} {x['delta_phi']:+9.4f} {x['rel_dev']:10.5f} "
              f"{x['dev_over_3sigma']:11.2f} {y['dev_over_3sigma']:11.2f}")

    nA = sum(r["ok"] for r in A)
    nB = sum(r["ok"] for r in B)
    worstA = max(A, key=lambda r: r["dev_over_3sigma"])
    worstB = max(B, key=lambda r: r["dev_over_3sigma"])
    print(f"\n  相容間隙：A（frozen）= {nA}/8｜B（scheme） = {nB}/8")
    print(f"  最強證據：A = {worstA['pair']} {worstA['dev_over_3sigma']:.1f}×3σ"
          f"｜B = {worstB['pair']} {worstB['dev_over_3sigma']:.1f}×3σ")

    d = json.load(open(os.path.join(DATA, "05_gap_spectrum.json"), encoding="utf-8"))
    reg = {r["pair"]: r["dev_over_3sigma"] for r in d["rows"]}
    ok_reg = all(abs(x["dev_over_3sigma"] - reg[x["pair"]]) < 1e-9 for x in A)
    chk("S2", ok_reg, f"口徑 A 與 data/05 逐項相符（n_ok={d['n_ladder_compatible']}）")

    chk("P5", nB > nA,
        f"口徑依賴：A {nA}/8 → B {nB}/8；最強 {worstA['dev_over_3sigma']:.1f}×3σ → {worstB['dev_over_3sigma']:.1f}×3σ"
        f" ⟹ 閘在 scheme σ 下{'失效' if nB == 8 else '仍部分成立'}")

    out = {"script": "11_sigma_scheme.py",
           "A": {"sigma": SIG_A, "rows": A, "n_ok": nA,
                 "worst": {"pair": worstA["pair"], "dev3": worstA["dev_over_3sigma"]}},
           "B": {"sigma": SIG_B, "rows": B, "n_ok": nB,
                 "worst": {"pair": worstB["pair"], "dev3": worstB["dev_over_3sigma"]}},
           "verdict": "閘屬口徑依賴：scheme σ 下 8/8 相容 ⟹ 不可作獨立排除依據" if nB == 8 else "閘在兩口徑下皆部分成立",
           "checks": checks, "n_pass": sum(1 for c in checks if c["pass"]), "n_total": len(checks)}
    json.dump(out, open(os.path.join(DATA, "11_sigma_scheme.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\nRESULT %d/%d PASS" % (out["n_pass"], out["n_total"]))
    print("[OUT] data/11_sigma_scheme.json")
    sys.exit(0 if out["n_pass"] == out["n_total"] else 1)


if __name__ == "__main__":
    main()