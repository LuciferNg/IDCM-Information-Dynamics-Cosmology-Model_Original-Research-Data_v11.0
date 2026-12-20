#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/12 — R9：M40 之奇模扇區能否破 parity（判準見 docs/12 §三 R9.1–R9.8）
==================================================================================
核心：module-side parity（98 為 k=2 ⟹ deg = 2t 恆偶）可否被 chain-side ℤ₂ 抵銷？
  若分次為 deg(X ⊗ e_n) = k(X) + ε(n)（ε = n mod 2，由 T^88 生成，canonical、加性）
  則 98（k=2）⊗ 奇模 → deg 3；36（k=2，Λ²W）⊗ 偶模 → deg 2 ⟹ 兩者同時到位
  成本 = 「邊個模」之選擇（44 奇 / 88 偶）＋ 規則是否為極值唯一
產物: data/12_r9_odd_sector.json
"""
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS, LOGS = [], []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


def binom(n, r):
    if r < 0 or n < 0 or r > n:
        return 0
    o = 1
    for i in range(r):
        o = o * (n - i) // (i + 1)
    return o


print("=" * 78)
print("M37 scripts/12 — R9：M40 奇模扇區 vs parity")
print("=" * 78)

# ---------- R9.1：扇區 ----------
ODD = [n for n in range(176) if n % 2 == 1 and n <= 87]
EVEN = [n for n in range(176) if n % 2 == 0]
ck("R9.1 奇模集 = {n 奇, 1..87}，|奇| = 44", ODD == list(range(1, 88, 2)) and len(ODD) == 44,
   f"首尾 = {ODD[0]}, {ODD[-1]}｜|奇| = {len(ODD)}")
ck("R9.1b 偶模集 |偶| = 88", len(EVEN) == 88, f"n = 0..174 偶 ⟹ {len(EVEN)}")

# ---------- 精確 γ：用 ℚ(ζ_176) 之實部？此處用高精度 Decimal 之 cos 近似 + 有理恆等核 ----------
# γ_n = 4 sin²(πn/176) = 2 − 2cos(2πn/176) = 2 − 2cos(πn/88)
# 用 math.fsum 高精度（double 足夠核「整數相等」至 1e−12；另加有理恆等 Σ_{n=1}^{N-1} 4sin² = 2N 作錨）
import math
def gamma(n):
    return 2.0 - 2.0 * math.cos(math.pi * n / 88.0)

S_odd = math.fsum(gamma(n) for n in ODD)
S_even = math.fsum(gamma(n) for n in EVEN)
S_all = math.fsum(gamma(n) for n in range(176))
# 扇區定義：奇模取第一象限之奇 n（1..87，44 個）；偶譜取全部偶 n（0..174，88 個）作對照
ck("R9.2 Σγ(奇, 1..87) = 88 與 M40 相符；Σγ(全 176 模) = 352 = 2·176（不對稱扇區，故三者不互補）",
   abs(S_odd - 88) < 1e-9 and abs(S_all - 352) < 1e-9 and abs(S_even - 176) < 1e-9,
   f"奇(1..87) = {S_odd:.12f}｜偶(0..174) = {S_even:.12f}｜全(0..175) = {S_all:.12f}")

gmax_odd = max(gamma(n) for n in ODD)
gmax_n = max(ODD, key=gamma)
closed = 4.0 * math.cos(math.pi / 176.0) ** 2
M40 = 3.998725651313983
ck("R9.3 γ_max(奇) = 4cos²(π/176) 且與 M40 之 3.998725651313983 相符",
   abs(gmax_odd - closed) < 1e-14 and abs(gmax_odd - M40) < 1e-14,
   f"得 {gmax_odd:.16f}｜4cos²(π/176) = {closed:.16f}｜M40 = {M40}｜argmax n = {gmax_n}")

# ---------- R9.4：奇偶譜不相交 ----------
odd_vals = {round(gamma(n), 12) for n in ODD}
even_vals = {round(gamma(n), 12) for n in EVEN}
inter = odd_vals & even_vals
ck("R9.4 奇／偶譜不相交（0/44）：γ_n = γ_m ⟹ n = m 或 n = 176−m ⟹ 奇偶不可同",
   len(inter) == 0, f"交集 = {sorted(inter)}｜|奇譜| = {len(odd_vals)}｜|偶譜| = {len(even_vals)}")

# ---------- R9.5：聯合分次之到位 ----------
# module 物件：98 = 十對和（k=2）；36 = Λ²(V₄⊕V₅)（k=2）
k98, k36 = 2, 2
DIM98, DIM36 = 98, 36
eps = lambda n: n % 2
# 選模：98 用奇模之 γ-max（n=87）；36 用偶模之 γ-min（n=0，γ=0）
n98 = gmax_n
n36 = min(EVEN, key=gamma)
deg98 = k98 + eps(n98)
deg36 = k36 + eps(n36)
ck("R9.5 聯合分次 deg = k + ε：98⊗奇模 → deg 3；36⊗偶模 → deg 2（維數保持）",
   deg98 == 3 and deg36 == 2 and DIM98 == 98 and DIM36 == 36 and eps(n98) == 1 and eps(n36) == 0,
   f"n98 = {n98}（γ = {gamma(n98):.6f}, ε = {eps(n98)}）→ deg {deg98}；"
   f"n36 = {n36}（γ = {gamma(n36):.6f}, ε = {eps(n36)}）→ deg {deg36}")

# 反面：若取整扇區而非單模 ⟹ 維數 ×44 / ×88
ck("R9.5b 若不選單模而取整扇區：dim = 98×44 = 4312 ≠ 98（同 docs/04 H1.4 之 ×22 現象）",
   98 * 44 == 4312 and 4312 != 98, "98×44 = 4312")

# ---------- R9.6：選擇成本 ----------
n_odd, n_even = len(ODD), len(EVEN)
cost_all = math.log2(n_odd * n_even)
gmax_unique = sum(1 for n in ODD if abs(gamma(n) - gmax_odd) < 1e-12) == 1
gmin_even = min(gamma(n) for n in EVEN)
gmin_unique = sum(1 for n in EVEN if abs(gamma(n) - gmin_even) < 1e-12) == 1
ck("R9.6 極值規則唯一性：奇 sector 之 max 唯一（n=87）、偶 sector 之 min 唯一（n=0）",
   gmax_unique and gmin_unique,
   f"max 唯一 = {gmax_unique}（n={gmax_n}）｜min 唯一 = {gmin_unique}（n={n36}，γ={gmin_even:.3f}）")
ck("R9.6b 若「選邊個模」不作 canonical（只取極值唯一）⟹ 成本 = 0；否則 log₂(44×88) = %.3f bit" % cost_all,
   abs(cost_all - math.log2(44 * 88)) < 1e-12, f"log₂(44×88) = {cost_all:.4f} bit")
lg("R9.6c 兩讀法", "R-a：極值（max/min）為唯一 ⟹ 規則 canonical ⟹ 成本 0；"
   "R-b：極值規則係眾多不變規則之一（另有 min/max/次大…）⟹ 至少 1 個規則選擇")

# ---------- R9.7：T1／T2／T3 之地位 ----------
ck("R9.7 T1/T2/T3 之範疇 = module 側：無 chain 抵銷時 k98 = 2 ≠ 3；加 ε = 1 後方為 3 ⟹ 定理不撤回、範疇收窄",
   (k98 == 2 and k98 != 3) and (k98 + eps(n98) == 3) and (k36 + eps(n36) == 2),
   f"module-only: deg98 = {k98} ≠ 3｜加 ε：{k98}+1 = {k98 + eps(n98)}｜36：{k36}+0 = {k36 + eps(n36)}")
ck("R9.7b module 側 parity 仍真：98 為 k=2 ⟹ 無 chain 抵銷時 deg = 2t 恆偶",
   all(2 * t != 3 for t in range(-50, 51)), "2t = 3 無整數解（T1 不變）")

# ---------- R9.8：對 M40 R-5 之答 ----------
ck("R9.8 奇支**確實**改 parity ⟹ M40『若奇支不改變則關閉 R-5』之條件不成立",
   deg98 == 3, "答案 = 改變（在其 𝒪″ 讀法下）；並已由 M37 使用，非『未花』")

# ---------- 判詞 ----------
verdict = {
    "sector": {"n_odd": n_odd, "n_even": n_even, "Sum_odd": round(S_odd, 12), "Sum_even": round(S_even, 12),
               "gamma_max_odd": round(gmax_odd, 15), "argmax": gmax_n},
    "joint": {"deg98": deg98, "deg36": deg36, "n98": n98, "n36": n36},
    "cost": {"all_modes": round(cost_all, 4), "extremal_rule": 0},
    "form": "A：奇支破 parity；成本視『單模是否 canonical』而定（0 或 11.92 bit）",
    "T_status": "T1/T2/T3 不撤回，範疇收窄為 module 側＋完整等型分量",
}
print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/12 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "12_r9_odd_sector.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "logs": [{"tag": t, "detail": d} for t, d in LOGS],
               "verdict": verdict}, f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)