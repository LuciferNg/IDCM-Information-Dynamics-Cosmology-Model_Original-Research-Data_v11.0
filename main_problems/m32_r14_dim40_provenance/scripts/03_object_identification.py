#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""03 — 身份鑑定：40 究竟係邊個對象？＋ corpus 算術審計（零浮點）

判準（跑前寫死）：
  G1 40 = φ(176)/2 = deg ℚ(ζ₁₇₆)⁺                        [40 有真載體]
  G2 20 = φ(88)/2  = deg ℚ(ζ₈₈)⁺  = dim span{1,γ}｜m=88   [m88 之真維數]
  G3 六鏈中，只有 m=176 之 span 維數 = 40                  [40 屬 176 鏈]
  G4 corpus §二一 之「φ(45)/2 = 6」為算術錯：φ(45)/2 = 12  [第二處 dim 錯]
  G5 「44 值塞 40 維」此前提在 m=88 之下不成立（真為 44 值塞 20 維）
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_cyclo as C

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DATA = os.path.join(HERE, "data")
DIMS = json.load(open(os.path.join(OUT_DATA, "01_exact_dims.json"), encoding="utf-8"))["chains"]

print("=" * 78)
print("M32/03 — 身份鑑定：40 之對象 ＋ corpus 算術審計")
print("=" * 78)

res = {"gates": [], "object": {}}
fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


phi176_half = C.phi(176) // 2
phi88_half = C.phi(88) // 2
gate("G1 40 = φ(176)/2 = deg ℚ(ζ₁₇₆)⁺", phi176_half == 40, f"φ(176)/2={phi176_half}")
gate("G2 20 = φ(88)/2 = dim span(m=88)", phi88_half == 20 and DIMS["88"]["dim_exact"] == 20,
     f"φ(88)/2={phi88_half}, dim={DIMS['88']['dim_exact']}")

owners = [m for m in DIMS if DIMS[m]["dim_exact"] == 40]
gate("G3 六鏈中維數 = 40 者只有 m=176", owners == ["176"], f"owners={owners}")

gate("G4 φ(45)/2 = 12（corpus 寫 6 為算術錯）", C.phi(45) // 2 == 12,
     f"φ(45)/2={C.phi(45)//2} ≠ 6")
gate("G5 m=88 為「44 值塞 20 維」，非 40 維", DIMS["88"]["dim_exact"] == 20,
     f"dim={DIMS['88']['dim_exact']}")

# 40 之三個可能身份，逐一給值
ident = {
    "φ(176)/2 = deg ℚ(ζ₁₇₆)⁺": phi176_half,
    "dim span{1,γ}｜m=176": DIMS["176"]["dim_exact"],
    "deg γ₁｜m=176": 40,
    "2 × φ(88)/2": 2 * phi88_half,
    "44 − 4": 40,
    "φ(88) = deg ℚ(ζ₈₈)": C.phi(88),
}
res["object"] = {k: v for k, v in ident.items()}

print("-" * 78)
print("  40 之候選身份（逐一給值）")
for k, v in ident.items():
    print(f"    {k:<34} = {v}")
print("-" * 78)
print("  判讀：")
print("    ① 40 有唯一結構載體 = 176 鏈（ℚ(ζ₁₇₆)⁺，φ(176)/2），其 span 之精確維數亦 = 40；")
print("    ② m=88 之 γ 落於 ℚ(ζ₁₇₆)⁺（包含關係真：γ_n(88)=γ_{2n}(176)），")
print("       但 span 之 ℚ-維數 = 20 = φ(88)/2 ⟹「40」係【環境域次數】誤作【span 維數】；")
print("    ③ 故 dim 40 ≠ 文檔錯值本身無意義，而係【別對象＋標籤錯】：")
print("       對象 = ℚ(ζ₁₇₆)⁺ / 176 鏈；錯 = 將 ambient field degree 寫成 m=88 之 dim。")
print("-" * 78)

res["gate_fail"] = fail
with open(os.path.join(OUT_DATA, "03_object_identification.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/03_object_identification.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
