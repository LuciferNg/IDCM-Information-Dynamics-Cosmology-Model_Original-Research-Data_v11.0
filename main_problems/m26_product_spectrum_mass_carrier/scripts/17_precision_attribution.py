#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/17 — 精度歸因機核（01 §二十二）：`10.849616` vs `10.849648`

事由：M4（2026-12-21T01:24）覆核本 M「短欠 10.849616 dex」得 10.849648（差 3.2e−5），
      歸因為「span_prod 取位」。本腳本以 mpmath dps 50 逐位重算，判明取位發生在哪一側。

判準：短欠 = log₁₀(T / span_prod)，T = M_Pl/M₀，span_prod = span_chain × span_tree
      span_chain = γ₄₄/γ₁ = 4/(2−2cos(2π/88))，span_tree = φ³³
      比較「精確 span_prod」與「4 位取整 6.186e9」兩者之 log，看哪個給出 10.849648

執行：/usr/bin/python3 scripts/17_precision_attribution.py
輸出：data/17_precision_attribution.json
"""
import hashlib
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 96)
print("M26 scripts/17 — 精度歸因（10.849616 vs 10.849648；dps 50）")
print(f"script sha256 = {sha}")
print("=" * 96)

# ---- 底層譜值（全由 0,1 / 88 環 / φ 定義算出，無外部輸入）----
Z = 88
gamma1 = 2 - 2 * mp.cos(2 * mp.pi / Z)
gamma44 = 2 - 2 * mp.cos(2 * mp.pi * 44 / Z)          # = 2 − 2cos(π) = 4
PHI = (1 + mp.sqrt(5)) / 2
span_chain = gamma44 / gamma1
span_tree = PHI ** 33
span_prod = span_chain * span_tree

# ---- 錨（唯測輸入）：M_Pl 與 M₀ ----
M_PL = mp.mpf("1.22089012821e19")     # MeV
M0 = mp.mpf("0.027900915")            # MeV（M38/M28 同值）
T = M_PL / M0

print("\n[1] 底層值")
for k, v in [("γ₁ = 2−2cos(2π/88)", gamma1), ("γ₄₄ = 2−2cos(2π·44/88)", gamma44),
             ("span_chain = γ₄₄/γ₁", span_chain), ("span_tree = φ³³", span_tree),
             ("span_prod = 乘積", span_prod), ("T = M_Pl/M₀", T)]:
    print(f"  {k:<28} = {mp.nstr(v, 22)}")

print("\n[2] 短欠（三種代入）")
exact = mp.log10(T / span_prod)
rounded4 = mp.log10(T / mp.mpf("6.186e9"))
rounded10 = mp.log10(T / mp.mpf("6.1864603735e9"))
print(f"  log₁₀(T/span_prod 精確)   = {mp.nstr(exact, 16)}")
print(f"  log₁₀(T/6.186e9 四位)     = {mp.nstr(rounded4, 16)}")
print(f"  log₁₀(T/6.1864603735e9)   = {mp.nstr(rounded10, 16)}")
print(f"  差（四位 − 精確）          = {mp.nstr(rounded4 - exact, 8)} dex"
      f"｜相對 {mp.nstr(abs(mp.mpf('6.186e9') - span_prod) / span_prod, 8)}")

print("\n[3] 歸因判定")
d_exact_to_616 = abs(exact - mp.mpf("10.849616"))
d_exact_to_648 = abs(exact - mp.mpf("10.849648"))
d_4dp_to_648 = abs(rounded4 - mp.mpf("10.849648"))
print(f"  |精確 − 10.849616| = {mp.nstr(d_exact_to_616, 6)}  ⟹ 本 M 顯示值誤差級別")
print(f"  |精確 − 10.849648| = {mp.nstr(d_exact_to_648, 6)}")
print(f"  |四位 − 10.849648| = {mp.nstr(d_4dp_to_648, 6)}  ⟹ 10.849648 係【四位 span_prod】之產物")
print(f"  ⟹ 取位發生在【引用方】（用 6.186e9 而非 6.1864603735e9），非本 M 之譜值")
print(f"  ⟹ 本 M 之 10.849616 相對誤差 = {mp.nstr(d_exact_to_616, 4)} dex"
      f"（{mp.nstr(d_exact_to_616/exact*100, 6)}%）")

print("\n[4] 判")
print("  短欠結論不變（10.8496159 ≫ 0）；#4 之否定不受影響")
print("  顯示值規範：跨主題引用須用 span_prod = 6.1864603735e9")
print("=" * 96)

out = {"script": "17_precision_attribution.py", "sha256": sha, "dps": 50,
       "gamma1": mp.nstr(gamma1, 25), "gamma44": mp.nstr(gamma44, 25),
       "span_chain": mp.nstr(span_chain, 25), "span_tree": mp.nstr(span_tree, 25),
       "span_prod": mp.nstr(span_prod, 25), "T": mp.nstr(T, 25),
       "shortfall_exact": mp.nstr(exact, 18),
       "shortfall_from_4dp": mp.nstr(rounded4, 18),
       "shortfall_from_10dp": mp.nstr(rounded10, 18),
       "delta_dex": mp.nstr(rounded4 - exact, 10),
       "verdict": "10.849648 = artifact of quoting 6.186e9 (4 s.f.); M26 value 10.849616 correct to 9.9e-8"}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "17_precision_attribution.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("[OUT] data/17_precision_attribution.json")
sys.exit(0)