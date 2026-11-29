#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/10 — ZK1（K_tree 分形遞歸／MERA）作為 M₀ 乾淨候選源：機械判生判死

來源：M30 → M26 handoff（2026-11-28T18:21）之 ZK1；原條目 = M14 `docs/55` §七(ii)。
判準（事前寫死，本 script 執行前）：
  S1 身份核：γ_n(N) ≡ γ̃_{2n}(2N)；中樞軸 γ_{N−n}(N) = γ_n(N)（代數恆等式 ⟹ 0 bit）
  S2 遞歸比 R 由譜強迫：R(N→2N) = span(2N)/span(N) = 4cos²(π/(2N)) = B − γ_1(2N)
  S3 深度 d 由 MERA 結構強迫 ∈ ℤ：{33（層數−1）, 34（層數）}
  S4 判死條件：若 {R^d, B^d : d ∈ {33,34}} 全部偏離目標 T = M_Pl/M₀，且
     log_B(T) 非整數（偏差 > 1e−6）⟹ ZK1 作 M₀ 源【死（無整數深度解）】
目標值：M_Pl = 1.22089012821e19 GeV、M₀ = 0.027900915 GeV（M30 正典）

執行：/usr/bin/python3 scripts/10_fractal_recursion_zk1.py
輸出：data/10_fractal_recursion.json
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

B = 4
LEVELS = 34                      # P10：ℓ = 0..33
DEPTHS = [LEVELS - 1, LEVELS]    # 33（粗粒化步數）, 34（層數）
MPL = mp.mpf("1.22089012821e19")
M0 = mp.mpf("0.027900915")

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 92)
print("M26 scripts/10 — ZK1 分形遞歸（MERA）作 M₀ 源：判生判死")
print(f"script sha256 = {sha}")
print("=" * 92)


def g(n, N):
    return 4 * mp.sin(mp.pi * n / N) ** 2


# ---------- S1 身份 ----------
m1 = max(abs(g(n, 88) - g(2 * n, 176)) for n in range(1, 45))
m2 = max(abs(g(88 - n, 88) - g(n, 88)) for n in range(1, 45))
print(f"\n[S1] γ_n(88) ≡ γ̃_2n(176)：max|差| = {mp.nstr(m1, 6)}")
print(f"     中樞軸 γ_88−n(88) = γ_n(88)：max|差| = {mp.nstr(m2, 6)}（dps 50 捨入）")
print(f"     ⟹ 兩者皆代數恆等式（4sin²(πn/88) ≡ 4sin²(2nπ/176)）⟹ 結構內容 0 bit")

# ---------- S2 遞歸比 ----------
span = {88: 1 / mp.sin(mp.pi / 88) ** 2, 176: 1 / mp.sin(mp.pi / 176) ** 2}
R = span[176] / span[88]
R_closed = 4 * mp.cos(mp.pi / 176) ** 2
B_minus_g1 = B - g(1, 176)
print(f"\n[S2] span(88)  = {mp.nstr(span[88], 16)}")
print(f"     span(176) = {mp.nstr(span[176], 16)}")
print(f"     R = span(176)/span(88) = {mp.nstr(R, 20)}")
print(f"     閉式核：4cos²(π/176) = {mp.nstr(R_closed, 20)}（差 {mp.nstr(abs(R-R_closed),6)}）")
print(f"             B − γ₁(176) = {mp.nstr(B_minus_g1, 20)}（差 {mp.nstr(abs(R-B_minus_g1),6)}）")
print(f"     ⟹ R = B − γ₁(2N) 精確；N→∞ 時 R → B = {B}（偏差 γ₁(176) = {mp.nstr(g(1,176),8)}）")

d_eff = mp.log(R) / mp.log(B)
print(f"     d_eff(chain, 88→176) = lnR/lnB = {mp.nstr(d_eff, 16)}（= 1 − {mp.nstr(1-d_eff,8)}）")
print(f"     對照：樹側每層比 = φ⁻¹ ⟹ d_eff(tree) = lnφ/lnB = {mp.nstr(mp.log((1+mp.sqrt(5))/2)/mp.log(4),12)}")

# ---------- S3/S4 目標與整數深度 ----------
T = MPL / M0
logB_T = mp.log(T) / mp.log(B)
print(f"\n[S3] T = M_Pl/M₀ = {mp.nstr(T, 20)}")
print(f"     log_4(T) = {mp.nstr(logB_T, 18)}（非整數；距最近整數 = "
      f"{mp.nstr(abs(logB_T - mp.nint(logB_T)), 8)}）")
print(f"     log_φ(T) = {mp.nstr(mp.log(T)/mp.log((1+mp.sqrt(5))/2), 14)}")

print(f"\n[S4] 整數深度之候選值（depth ∈ {DEPTHS}）")
rows = []
for d in DEPTHS:
    for name, base in (("R", R), ("B", mp.mpf(B))):
        val = base ** d
        dev = val / T - 1
        rows.append({"base": name, "d": d, "value": mp.nstr(val, 12), "dev": mp.nstr(dev, 6)})
        print(f"     {name}^{d} = {mp.nstr(val, 12):>16}｜dev = {mp.nstr(dev*100, 8):>12}%")
best = min(rows, key=lambda r: abs(mp.mpf(r["dev"])))
print(f"     最近者 = {best['base']}^{best['d']}，dev = {mp.nstr(mp.mpf(best['dev'])*100, 8)}%")

non_int = abs(logB_T - mp.nint(logB_T)) > mp.mpf("1e-6")
all_far = all(abs(mp.mpf(r["dev"])) > mp.mpf("0.01") for r in rows)
print("\n" + "=" * 92)
print(f"判：log_4(T) 非整數 = {non_int}｜全部整數深度候選偏離 > 1% = {all_far}")
if non_int and all_far:
    print("  🔴 ZK1【死（無整數深度解）】：深度由 MERA 結構強迫 ∈ ℤ，而所需指數 34.284 非整數；")
    print("     最佳整數解偏離 ≫ 1%（見上表）⟹ 分形遞歸【唔可以】作 M₀ 之乾淨候選源。")
    print("     附：若放寬為實數深度，0.284 之調整量無任何已註冊結構來源 ⟹ 違零參數（dof≠0）。")
    verdict = "dead (no integer depth)"
else:
    verdict = "alive"
    print("  🟡 有整數深度候選落 1% 內 ⟹ 需進一步 null 與樣本外檢定。")
print("=" * 92)

out = {"script": "10_fractal_recursion_zk1.py", "sha256": sha,
       "identity_max_diff": [mp.nstr(m1, 6), mp.nstr(m2, 6)],
       "span": {str(k): mp.nstr(v, 16) for k, v in span.items()},
       "R": mp.nstr(R, 20), "R_closed_4cos2": mp.nstr(R_closed, 20),
       "B_minus_g1": mp.nstr(B_minus_g1, 20), "d_eff_chain": mp.nstr(d_eff, 16),
       "T": mp.nstr(T, 20), "log4_T": mp.nstr(logB_T, 18),
       "depths": DEPTHS, "candidates": rows, "nearest": best,
       "verdict": verdict}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "10_fractal_recursion.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("\n[OUT] data/10_fractal_recursion.json")
sys.exit(0)
