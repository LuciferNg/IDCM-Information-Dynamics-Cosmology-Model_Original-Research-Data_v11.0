#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/12 — FAM3 缺陷／阻挫「類數」族之整數障礙（L1）

關閉 ①（腳本歸檔）之真缺口：docs/07 §5 FAM3 引「最小 |Δk| = 0.0586 vs 容差 6.7e−6（8,700×）」，
但此前只存在 scratch 探針、未入 scripts/。本支為正典 L1，並輸出 data/12。

命題：若 M₀ 標度由「缺陷類／阻挫類個數 k」生成，必形如 N_O38 = b^k（b 結構底、k 整數）。
判死判準：|k − round(k)| ≤ tol_k，tol_k = ΔlnN / ln b，ΔlnN 由 N_O38 測量精度推。
"""
import json, os, sys
import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


gate = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))
N = mp.mpf(gate["N_O38"])
TOL = mp.mpf("5e-5")                    # docs/00 §一 凍結容差（值空間）
BASES = [2, 4, 5, 6, 15, 16, 20, 24, 30, 44, 60, 88, 90, 176, 421]

rows = []
for b in BASES:
    k = mp.log(N) / mp.log(b)
    ki = int(mp.nint(k))
    dk = abs(k - ki)
    tol_k = mp.log(1 + TOL) / mp.log(b)     # 值空間 tol → k 空間
    rows.append({"base": b, "k": mp.nstr(k, 12), "k_int": ki,
                 "abs_dk": mp.nstr(dk, 6), "tol_k": mp.nstr(tol_k, 4),
                 "ratio": mp.nstr(dk / tol_k, 6),
                 "value_dev": mp.nstr((mp.mpf(b) ** ki) / N - 1, 6)})

print(f"{'base':>5} {'k':>16} {'int':>4} {'|Δk|':>10} {'tol_k':>9} {'ratio':>10} {'b^k/N−1':>10}")
for r in rows:
    print(f"{r['base']:>5} {r['k']:>16} {r['k_int']:>4} {r['abs_dk']:>10} {r['tol_k']:>9} "
          f"{r['ratio']:>10} {r['value_dev']:>10}")

worst = min(rows, key=lambda r: float(r["abs_dk"]))
chk("12.1 15 個結構底全部 |Δk| > tol_k（無整數類數解）",
    all(mp.mpf(r["abs_dk"]) > mp.mpf(r["tol_k"]) for r in rows), "")
chk("12.2 最小 |Δk| = 0.0586（底 20；tol 1e−3）",
    worst["base"] == 20 and abs(mp.mpf(worst["abs_dk"]) / mp.mpf("0.0586") - 1) < mp.mpf("1e-3"),
    f"base={worst['base']} |Δk|={worst['abs_dk']}")
chk("12.3 最小比值 ≥ 3,000×（凍結 tol=5e−5 之保守換算）",
    float(worst["ratio"]) >= 3000, f"ratio={worst['ratio']}")
chk("12.4 取整後值偏差 ≥ 19%（b^k 本身亦不吻合）",
    min(abs(mp.mpf(r["value_dev"])) for r in rows) > mp.mpf("0.19"),
    f"min|dev|={mp.nstr(min(abs(mp.mpf(r['value_dev'])) for r in rows),4)}")

out = {"target": mp.nstr(N, 25), "tol_value": mp.nstr(TOL, 4), "rows": rows,
       "min_abs_dk": worst["abs_dk"], "min_base": worst["base"],
       "min_ratio": worst["ratio"], "verdict": "FAM3 死（類數版本無整數解）",
       "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "12_defect_count_family.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/12 類數族：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
