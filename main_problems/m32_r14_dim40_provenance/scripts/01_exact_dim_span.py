#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""01 — 精確計算 dim_ℚ span{1, γ_1..γ_{m−1}}（六鏈），零浮點

γ_n = 4sin²(πn/m) = 2 − (ζ_m^n + ζ_m^{−n}) ∈ ℚ(ζ_m)⁺（次數 φ(m)/2 為上界）。
判準（跑前寫死）：
  G1 dim(m) ≤ φ(m)/2（全六鏈，上界）
  G2 dim(88) = 20       ← 與 corpus「m88 dim 40」對撞之主判
  G3 dim(176) = 40      ← 檢定 40 是否屬 176 鏈（別對象假說）
  G4 dim(45) 值本身     ← 記錄（corpus §二一 寫 6，需核）
"""
import json
import os
import sys
import time
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_cyclo as C

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DATA = os.path.join(HERE, "data")
CHAINS = (45, 60, 88, 90, 176, 180)

print("=" * 78)
print("M32/01 — 精確 ℚ-維數：span{1, γ_n}（γ_n = 2 − (ζ^n + ζ^{−n})）")
print("=" * 78)

res = {"chains": {}, "gates": []}
fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


for m in CHAINS:
    t0 = time.time()
    vecs = C.power_vectors(m)
    one = [Fraction(0)] * C.phi(m)
    one[0] = Fraction(1)
    rows = [one] + [C.gamma_vec(m, n, vecs) for n in range(1, m)]
    dim = C.rank_frac(rows)
    bound = C.phi(m) // 2
    dt = time.time() - t0
    res["chains"][str(m)] = {
        "phi": C.phi(m), "bound_phi_half": bound, "dim_exact": dim,
        "n_generators": len(rows), "achieved_bound": dim == bound,
        "seconds": round(dt, 2),
    }
    print(f"  m = {m:<4} φ(m) = {C.phi(m):<3} 上界 φ/2 = {bound:<3} "
          f"⟹ dim_ℚ span{{1,γ_1..γ_{m-1}}} = {dim:<3} "
          f"{'（達上界）' if dim == bound else '（未達上界）'}  [{dt:.1f}s]")

print("-" * 78)
for m in CHAINS:
    gate(f"G1 dim(m={m}) ≤ φ(m)/2", res["chains"][str(m)]["dim_exact"] <= res["chains"][str(m)]["bound_phi_half"],
         f"dim={res['chains'][str(m)]['dim_exact']} ≤ {res['chains'][str(m)]['bound_phi_half']}")
gate("G2 dim(m=88) = 20", res["chains"]["88"]["dim_exact"] == 20, f"got={res['chains']['88']['dim_exact']}")
gate("G3 dim(m=176) = 40", res["chains"]["176"]["dim_exact"] == 40, f"got={res['chains']['176']['dim_exact']}")
print("-" * 78)
print("  判讀：")
print("    m=88 之 γ 實張 %d 維（φ(88)/2 = 20）⟹ corpus 之「m88 dim 40」不可能係 span{1,γ} 之維數"
      % res["chains"]["88"]["dim_exact"])
print("    m=176 實張 %d 維 ⟹ 40 = φ(176)/2 有真實載體（176 鏈），但唔係 m=88 之對象"
      % res["chains"]["176"]["dim_exact"])
print("-" * 78)

res["gate_fail"] = fail
with open(os.path.join(OUT_DATA, "01_exact_dims.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/01_exact_dims.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
