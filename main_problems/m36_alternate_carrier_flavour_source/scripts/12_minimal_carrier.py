#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M36 scripts/12 — 最小載體：C13 族內「能命名全部 9 比」之最小 M 與其成本 C*

背景：docs/07 之判別成本 C = Σ_k log₂[M(M−1)/E_k] 在 M = 33,660（C13，m = 0..33）為 111.3925 bit。
      但 M 唔係自由參數：C13 族 = (γ_i+γ_j)·φ^(291.5−m)，m 之個數決定 M 與 log 跨度。
      問題（依「存在成本最小化」原則）：族內能【命名全部 9 比】（每個 E_k ≥ 1）之最小 m 係幾多？
      其 M*、C* 係幾多？M = 34 之 111.39 係唔係最小成本？

跑前凍結（判準）：
  P1  族：chs = log(γ_i+γ_j)（i≤j，990 個）；lm(m_max) = { (291.5−m)·logφ : m = 0..m_max−1 }
      譜 = chs + lm（log 域相加 = 乘積）；M = 990·m_max
  P2  E_k 用 scripts/06 之 pair_scan（searchsorted，索引集合；已由 02 S3 對 naive 核過）
  P3  C(m_max) = Σ_k log₂[M(M−1)/E_k]；任一 E_k = 0 ⟹ C = ∞
  P4  判：m* = 最小之 m_max 使全部 E_k ≥ 1；報 M*、C*；並與 C(34) = 111.3925 比較
自審：
  S1  C(34) 必須復現 111.392455（±1e−6）—— 與 data/06 對賬
  S2  M = 990·m_max 逐項正確
  S3  E_k(m_max) 對每個比皆【單調不減】（加點只會加窗內態）
執行：/usr/bin/python3 scripts/12_minimal_carrier.py
輸出：data/12_minimal_carrier.json、logs/12.txt
"""
import importlib.util
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGP = math.log((1 + math.sqrt(5)) / 2)
R9 = ["t/u", "tau/e", "b/u", "c/u", "mu/e", "b/s", "tau/mu", "t/c", "s/d"]

spec = importlib.util.spec_from_file_location("m36_06", os.path.join(HERE, "06_posthoc_mixed.py"))
m06 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m06)

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


CHS = None


def build(m_max):
    global CHS
    if CHS is None:
        g = [4 * math.sin(math.pi * n / 88) ** 2 for n in range(1, 45)]
        CHS = [math.log(g[i] + g[j]) for i in range(44) for j in range(i, 44)]
    lm = [(291.5 - m) * LOGP for m in range(m_max)]
    return np.array(sorted(x + y for x in CHS for y in lm))


def main():
    print("=" * 100)
    print("M36 scripts/12 — 最小載體：C13 族內能命名 9 比之最小 M 與 C*")
    print("=" * 100)
    tgt = {k: m06.target(*k.split("/")) for k in R9}

    table = []
    prev_E = {k: 0 for k in R9}
    mono_ok = True
    for m_max in range(1, 35):
        s = build(m_max)
        M = s.size
        chk_row = {"m_max": m_max, "M": M}
        if M != 990 * m_max:
            chk("S2", False, f"m_max={m_max} M={M} ≠ {990*m_max}")
        E = {}
        for k in R9:
            t, w = tgt[k]
            _, e = m06.pair_scan(s, t, w)
            E[k] = e
            if e < prev_E[k]:
                mono_ok = False
            prev_E[k] = e
        if all(v >= 1 for v in E.values()):
            C = sum(math.log2(M * (M - 1) / E[k]) for k in R9)
        else:
            C = None
        chk_row.update({"E": E, "E_min": min(E.values()), "C": C})
        table.append(chk_row)
        cs = "∞" if C is None else f"{C:8.4f}"
        print(f"  m_max={m_max:>2} M={M:>6} E_min={min(E.values()):>6} "
              f"E(μ/e)={E['mu/e']:>5} C={cs}")

    chk("S3", mono_ok, "E_k 對每個比皆單調不減（加點只增窗內態）")

    finite = [r for r in table if r["C"] is not None]
    first = finite[0] if finite else None
    last = table[-1]
    chk("P1", first is not None, f"最小可命名 m* = {first['m_max'] if first else '無'}（M* = {first['M'] if first else '—'}）")
    chk("P4", first is not None and last["C"] is not None,
        f"C* = {first['C']:.6f}（m*={first['m_max']}, M*={first['M']}）｜C(34) = {last['C']:.6f}｜差 = {last['C']-first['C']:+.6f}")
    chk("S1", abs(last["C"] - 111.392455) < 1e-6, f"C(34) = {last['C']:.6f} 復現 data/06 之 111.392455")

    # 成本最小值（不限「全可達」；全可達集合內找 min）
    best = min(finite, key=lambda r: r["C"])
    print(f"\n  族內全可達集合之最小成本：m_max={best['m_max']}（M={best['M']}）C = {best['C']:.6f}")
    print(f"  最小可命名點：m_max={first['m_max']}（M={first['M']}）C = {first['C']:.6f}")

    out = {"script": "12_minimal_carrier.py", "table": table,
           "m_star": first["m_max"] if first else None,
           "M_star": first["M"] if first else None,
           "C_star": first["C"] if first else None,
           "C_at_34": last["C"],
           "argmin_C": {"m_max": best["m_max"], "M": best["M"], "C": best["C"]},
           "checks": checks, "n_pass": sum(1 for c in checks if c["pass"]), "n_total": len(checks)}
    json.dump(out, open(os.path.join(DATA, "12_minimal_carrier.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\nRESULT %d/%d PASS" % (out["n_pass"], out["n_total"]))
    print("[OUT] data/12_minimal_carrier.json")
    sys.exit(0 if out["n_pass"] == out["n_total"] else 1)


if __name__ == "__main__":
    main()