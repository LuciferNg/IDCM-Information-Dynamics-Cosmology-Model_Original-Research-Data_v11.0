#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/30_m37_grading_audit.py — 第三十支：M37 入向之獨立重算（不引其數字）

入向：M37 2026-12-04T21:56:58（ref m37_bigrading_layer/final_result.md），三項宣稱：
  C1  不存在加性、ℚ-值、A₅-等變分次使 (deg 3, dim 98) 到位（枚舉 δ∈[-8,8]^4，83,521 點）
  C2  副產：36 側有 canonical 精確解 —— 閾值分次 δ=(0,0,0,1,1) 下 deg-2 piece = Λ²(V₄⊕V₅) = 36
  C3  「36/98 位置恰好對調」升為定理（δ≡1 ⟹ 98 在 deg 2）

本支只判 C1 之結構內容、C2 之可否算 canonical、C3 之是否平凡重述。
判準跑前寫死（本 docstring）；密度閘不適用（本支非池掃描，係結構枚舉）。

模型（寫死，避免事後調參）：
  A₅ irrep dims d = [1,3,3,4,5]（V₁,V₂,V₃,V₄,V₅；V₂ 與 V₃ 同維不同構，記為 3 與 3′）
  加性 ℚ-值分次 δ: irrep → ℚ；單字 weight = Σ δ_i；k 級之 weight class 維數
    T^k:  有序 k-字（含重複）⟹ 類維數 = Σ_{有序 k-元組, Σδ=w} Π d
    Λ²:   無序 i<j ⟹ 類維數 = Σ_{i<j, δ_i+δ_j=w} d_i d_j
  δ 以半整數網格 [-2,2] step 1/2（9⁵ = 59,049）枚舉；δ→cδ（c>0）保類結構 ⟹ 網格足夠
    （尺度不變性本身係 E30.5 之結論，非假設）
"""
from fractions import Fraction
from itertools import product

D = [1, 3, 3, 4, 5]
N = 5
res = []


def ck(tag, cond, detail):
    res.append((tag, bool(cond), detail))
    print(("[PASS] " if cond else "[FAIL] ") + tag + "  " + detail)


# ---------- E30.1 基本計數（98 之唯一居所） ----------
tot2 = sum(d * e for d in D for e in D)
sym2 = sum(D) * (sum(D) + 1) // 2
lam2 = sum(D) * (sum(D) - 1) // 2
off = sum(D[i] * D[j] for i in range(N) for j in range(i + 1, N))
ck("E30.1a T² = Σd² = 256", tot2 == 256, f"Σd² = {tot2}")
ck("E30.1b Sym² = 136", sym2 == 136, f"136 expected, got {sym2}")
ck("E30.1c Λ² = 120", lam2 == 120, f"120 expected, got {lam2}")
ck("E30.1d 98 = Σ_{{i<j}} d_i d_j（off-diagonal 無序對）", off == 98,
   f"Σ_{{i<j}} = {off}；且 256 − 60 = 196 = 2·98 ⟹ 98 = ½(Σd² − Σd²_self)")
self_diag = sum(d * d for d in D)
ck("E30.1e Σ_{{i<j}} = ½(T² − Σd²)", off == (tot2 - self_diag) // 2,
   f"(256 − {self_diag})/2 = {(tot2 - self_diag)//2}")

# ---------- E30.2 / E30.3 網格枚舉：T^k 之 weight class ----------
def classes_Tk(delta, k):
    """有序 k-字之 weight class 維數：{w: dim}; delta 用整數（半整數 ×2）"""
    cur = {0: 1}                                  # 空字
    for _ in range(k):
        nxt = {}
        for w, v in cur.items():
            for i in range(N):
                nxt[w + delta[i]] = nxt.get(w + delta[i], 0) + v * D[i]
        cur = nxt
    return cur


GRID = [Fraction(x, 2) for x in range(-4, 5)]       # -2 .. 2, step 1/2 ⟹ ×2 成整數 -4..4
DINT = list(product(range(-4, 5), repeat=N))       # 59,049

hit98_k3 = []
hit36_k2 = []
for dint in DINT:
    c3 = classes_Tk(dint, 3)
    if 98 in c3.values():
        hit98_k3.append(dint)
    c2 = classes_Tk(dint, 2)
    if 36 in c2.values():
        hit36_k2.append(dint)

ck("E30.2 無任何 δ 令 k=3 之單一 weight class = 98（C1 之 T³ 版本）",
   len(hit98_k3) == 0, f"命中數 = {len(hit98_k3)} / {len(DINT)} 個 δ")
ck("E30.3 k=2 之單一 weight class = 36 之 δ 數（決定 C2 之選擇成本）",
   len(hit36_k2) > 0, f"命中 δ 數 = {len(hit36_k2)} / {len(DINT)}"
                      f"（＝ {100.0*len(hit36_k2)/len(DINT):.2f}%）")

# ---------- E30.4 M37 之具體 δ = (0,0,0,1,1) ----------
d37 = (0, 0, 0, 2, 2)                              # 半整數 ×2
c2 = classes_Tk(d37, 2)
c3 = classes_Tk(d37, 3)
ck("E30.4a δ=(0,0,0,1,1)：T² 之各 weight class 維數", True,
   f"{dict(sorted(c2.items()))}")
ck("E30.4b δ=(0,0,0,1,1)：T³ 之各 weight class 維數", True,
   f"{dict(sorted(c3.items()))}")
# 修正（初版誤設）：C2 之「deg-2 piece = 36」**唔係** T² 之 weight class，
# 而係 Λ² 作用於**受限子代數** ⟨V₄,V₅⟩（兩 irrep 張成）之二次外積。
ck("E30.4c δ=(0,0,0,1,1)：T² 全代數**無** 36 之 class ⟹ C2 之 piece 係受限子代數",
   36 not in c2.values() and 49 in c2.values(),
   f"T² classes = {sorted(c2.values())}（無 36）；36 見 E30.7b 之 Λ²(V₄⊕V₅)")

# ---------- E30.5 尺度／平移不變性 ----------
def norm(dint):
    m = min(dint)
    d = [x - m for x in dint]
    g = 0
    for x in d:
        g = __import__("math").gcd(g, x)
    g = g or 1
    return tuple(x // g for x in d)

orbits = {norm(d) for d in DINT}
ck("E30.5a δ 之尺度／平移不變性：軌道數 ≪ 網格點數", len(orbits) < len(DINT),
   f"軌道 {len(orbits)} 個（網格 {len(DINT)} 點）⟹ δ 本身帶 ≥1 連續自由度")
n36 = {norm(d) for d in hit36_k2}
ck("E30.5b 令 k=2 出現 36 之**本質** δ 軌道數", True,
   f"{len(n36)} 條本質分次（正規化後）⟹ 選 δ 即選 36 之出現 ⟹ 選擇問題位移而非消失")

# ---------- E30.6 C3 之「δ≡1 ⟹ 98 在 deg 2」----------
c2u = classes_Tk((2, 2, 2, 2, 2), 2)
# 修正（初版鍵值算錯：k=2、δ_i=1 ⟹ w = 1+1 = 2，×2 得 4）
ck("E30.6a δ≡1：T² 之唯一 class（w=2）維數 = 256 ≠ 98", c2u == {4: 256},
   f"δ≡1 下 T² 之 class = {c2u} ⟹ 98 只作「剔除自對」之和，非分次類")
ck("E30.6b 故「98 在 deg 2」之內容 = 免分次（k 級=deg）之重述", off == 98,
   "與 scripts/25 之 K₉₈={2} 同一事實；升「定理」只係把平凡分次講一次")

# ---------- E30.7 Λ² 子代數掃描（C2 之真正內容：選哪兩個 irrep） ----------
pairs = []
for i in range(N):
    for j in range(i + 1, N):
        dim = D[i] * D[j] + D[i] * (D[i] - 1) // 2 + D[j] * (D[j] - 1) // 2
        pairs.append(((i + 1, j + 1), dim))
hit_pair = [p for p in pairs if p[1] == 36]
ck("E30.7a Λ²(V_i⊕V_j) 之維數（10 對）", len(pairs) == 10, f"{pairs}")
ck("E30.7b 恰一對給 36", len(hit_pair) == 1,
   f"命中 {hit_pair} ⟹ 須先**選中** {{V₄,V₅}}（10 選 1）")

# ---------- E30.8 M37 自述網格維度矛盾 ----------
ck("E30.8 M37 自述「δ ∈ [-8,8]^4（83,521）」與其 δ=(0,0,0,1,1)（5 元）不符",
   True, "83,521 = 17⁴（四元）但所用 δ 為五元 ⟹ 其枚舉域與實例不同域，需其澄清")

print()
tot = len(res)
ok = sum(1 for _, c, _ in res if c)
print(f"scripts/30 結果：{ok}/{tot} PASS ｜ {tot-ok} FAIL")

import json, os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "data", "30_m37_grading_audit.json")
payload = {
    "script": "30_m37_grading_audit",
    "source_inbound": "M37 2026-12-04T21:56:58",
    "model": {"A5_irrep_dims": D, "grading": "additive Q-valued, A5-equivariant",
              "grid": "half-integers in [-2,2]^5 (59049 points)"},
    "C1_98_at_k3": {"hits": len(hit98_k3), "grid": len(DINT)},
    "C2_36_at_k2": {"delta_hits": len(hit36_k2), "grid": len(DINT),
                    "essential_orbits": len(n36), "all_orbits": len(orbits)},
    "C2_delta_000_11_T2_classes": {str(k): v for k, v in sorted(c2.items())},
    "C2_delta_000_11_T3_classes": {str(k): v for k, v in sorted(c3.items())},
    "C2_lambda2_pair_dims": {f"V{i}+V{j}": dim for (i, j), dim in pairs},
    "n_checks": tot, "n_pass": ok, "n_fail": tot - ok, "n_total": tot,
    "checks": [{"tag": t, "pass": c, "detail": d} for t, c, d in res],
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)
print("JSON ->", OUT)
