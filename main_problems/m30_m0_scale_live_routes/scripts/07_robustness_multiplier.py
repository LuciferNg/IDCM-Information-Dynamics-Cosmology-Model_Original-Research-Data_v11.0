#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/07 — 穩健性：乘子延伸（封『結構整數乘子』漏洞）

docs/00 §二 之凍結族不含乘子；本檔補做敏感性：F1／F2 × {44,88,90,176,421}。
若仍 0 命中（@5e−5 與 @1e−3），則『加一個結構整數乘子就能湊中』之漏洞亦封。
本檔**不**改判詞；只作完備性補強（輸出獨立 JSON 並在 docs/02 附註）。
"""
import json, os, sys
import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_spectrum as L

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
TOL = mp.mpf("5e-5")

P, F = [], []


def chk(tag, cond, detail=""):
    (P if cond else F).append(tag)
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


T = mp.mpf(json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))["N_O38"])
base = L.fam_F1() + L.fam_F2()
MULT = [44, 88, 90, 176, 421]
rows = []
for m in MULT:
    for c in base:
        v = (mp.mpf(c["v"].numerator) / mp.mpf(c["v"].denominator)) * m
        rows.append((abs(v - T) / T, m, c["fam"], c["k"], mp.nstr(v, 12)))
rows.sort(key=lambda r: float(r[0]))

hits_tol = [r for r in rows if r[0] <= TOL]
hits_1e3 = [r for r in rows if r[0] <= mp.mpf("1e-3")]
print(f"  候選 {len(rows)}；最近 dev={mp.nstr(rows[0][0],6)} ({rows[0][1]}×{rows[0][2]} k={rows[0][3]})")
for r in rows[:5]:
    print(f"    dev={mp.nstr(r[0],6)}  {r[1]}×{r[2]}(k={r[3]}) = {r[4]}")

chk("7.1 乘子延伸 @tol=5e−5 ⟹ 0 命中", len(hits_tol) == 0, f"{len(hits_tol)}/{len(rows)}")
chk("7.2 乘子延伸 @1e−3 ⟹ 0 命中（連陷阱門檻亦無）", len(hits_1e3) == 0, f"{len(hits_1e3)}")
chk("7.3 最近 dev ≥ 0.1（比陷阱門檻 3% 遠 3 倍以上）",
    rows[0][0] >= mp.mpf("0.1"), mp.nstr(rows[0][0], 6))

out = {"multipliers": MULT, "n_cand": len(rows), "hits_tol": len(hits_tol),
       "hits_1e3": len(hits_1e3), "nearest": {"dev": mp.nstr(rows[0][0], 6),
       "mult": rows[0][1], "fam": rows[0][2], "k": rows[0][3], "value": rows[0][4]},
       "pass": len(P), "fail": len(F), "failed": F}
json.dump(out, open(os.path.join(DATA, "07_robustness_multiplier.json"), "w"), ensure_ascii=False, indent=1)
print(f"\n=== M30/07 乘子穩健性：{len(P)} PASS / {len(F)} FAIL ===")
sys.exit(0 if not F else 1)
