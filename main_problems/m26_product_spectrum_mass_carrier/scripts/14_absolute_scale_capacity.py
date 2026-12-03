#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/14 — P5／P7 之 M26 側封口：乘積譜可否承載【絕對標度比】？

問題：M30／M8 之殘留 = M₀ 之絕對標度（`T ≡ M_Pl/M₀ = 4.3758e20`）。
      本 M 唔判標度來源（屬 M30），但可判【乘積譜能否承載 T 作比值】—— 純承載力問題，屬 M26。

判（事前寫死）：
  承載 ⟺ T ≤ span_prod（乘積譜比值之最大跨度）
  若 T ≫ span_prod ⟹ 乘積譜【結構上不可】承載絕對標度比 ⟹ 標度路線唔可以由本載體出發（封）
  並求「需多大環長 N 才夠」（span(N) ≈ 1/sin²(π/N) ≈ (N/π)²）

執行：/usr/bin/python3 scripts/14_absolute_scale_capacity.py
輸出：data/14_absolute_scale_capacity.json
"""
import hashlib
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

PHI = (1 + mp.sqrt(5)) / 2
KLEVEL = 34
MPL = mp.mpf("1.22089012821e19")
M0 = mp.mpf("0.027900915")

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 88)
print("M26 scripts/14 — 絕對標度比之承載力（P5／P7 之 M26 側封口）")
print(f"script sha256 = {sha}")
print("=" * 88)

span_chain = 4 / (4 * mp.sin(mp.pi / 88) ** 2)      # γ_44/γ_1
span_tree = PHI ** (KLEVEL - 1)                      # φ^33
span_prod = span_chain * span_tree
T = MPL / M0

print(f"\nspan_chain = {mp.nstr(span_chain, 16)}")
print(f"span_tree  = φ³³ = {mp.nstr(span_tree, 16)}")
print(f"span_prod  = {mp.nstr(span_prod, 16)}")
print(f"T = M_Pl/M₀ = {mp.nstr(T, 16)}")
short = mp.log10(T / span_prod)
print(f"\n[判] T / span_prod = {mp.nstr(T/span_prod, 10)} ⟹ 短欠 {mp.nstr(short, 8)} dex"
      f" ⟹ {'🔴 承載不可能' if T > span_prod else '✅ 可承載'}")

# 需要幾大環？（span(N) = 1/sin²(π/N)）
def span_N(N):
    return 1 / mp.sin(mp.pi / N) ** 2


lo, hi = mp.mpf(88), mp.mpf(1e14)
for _ in range(300):
    mid = mp.sqrt(lo * hi)
    if span_N(mid) * span_tree >= T:
        hi = mid
    else:
        lo = mid
Nreq = mp.sqrt(lo * hi)
print(f"    環加倍族：需 N ≈ {mp.nstr(Nreq, 8)}（modes ≈ {mp.nstr(Nreq/2, 8)}）方夠"
      f"｜正典 88 之 {mp.nstr(Nreq/88, 6)}×")
print(f"    對照：span(704) = {mp.nstr(span_N(704), 8)}｜span(10⁶) = {mp.nstr(span_N(mp.mpf(1e6)), 8)}"
      f"｜span(10¹⁰) = {mp.nstr(span_N(mp.mpf(1e10)), 8)}")
steps_comp = mp.log(T / span_chain) / mp.log(PHI)     # 組合需求（鏈固定 88）
steps_tree = mp.log(T) / mp.log(PHI)                     # 若全靠樹（標籤易誤讀）
print(f"    樹側（組合）：φ-步數 = ln(T/span_chain)/lnφ = {mp.nstr(steps_comp, 10)}"
      f" ⟹ 層數 K ≈ {mp.nstr(steps_comp + 1, 10)}（現 34 層）"
      f"｜若【全靠樹】：{mp.nstr(steps_tree, 8)} 步（此值非組合需求）")

print("\n" + "=" * 88)
print("判：")
print(f"  🔴 乘積譜【結構上不可】承載 T = M_Pl/M₀（短欠 {mp.nstr(short,6)} dex；環族需 N≈{mp.nstr(Nreq,4)}，"
      f"即 88 環之 {mp.nstr(Nreq/88,4)}×；樹側需 {mp.nstr(steps_comp,6)} 步＝K≈{mp.nstr(steps_comp+1,5)} 層 vs 現 34）")
print("  ⟹ P5／P7（絕對標度／Λ operator identity）之出口【不在乘積譜】，須由 M30／M8 之譜外機制提供")
print("  ⟹ 本 M 內封；跨主題只 register handoff（M30 為既有收件方）")
print("=" * 88)

out = {"script": "14_absolute_scale_capacity.py", "sha256": sha,
       "span_chain": mp.nstr(span_chain, 16), "span_tree": mp.nstr(span_tree, 16),
       "span_prod": mp.nstr(span_prod, 16), "T": mp.nstr(T, 16),
       "shortfall_dex": mp.nstr(short, 8), "T_over_span": mp.nstr(T / span_prod, 10),
       "N_required": mp.nstr(Nreq, 8), "N_required_over_88": mp.nstr(Nreq / 88, 6),
       "K_steps_composed": mp.nstr(steps_comp, 12), "K_layers_composed": mp.nstr(steps_comp + 1, 12),
       "K_steps_tree_only": mp.nstr(steps_tree, 12),
       "verdict": "product spectrum cannot carry absolute scale ratio"}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "14_absolute_scale_capacity.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("\n[OUT] data/14_absolute_scale_capacity.json")
sys.exit(0)