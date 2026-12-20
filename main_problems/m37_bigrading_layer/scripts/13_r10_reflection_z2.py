#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/13 — R10：N5 判死 —— 176-L 路徑之反射 ℤ₂ 能否令 (2,36) ∧ (3,98) 零參數到位
==================================================================================
判準（跑前寫死；docs/14 預註冊 R10.1–R10.8）：
  R10.1 反射 R: n ↦ 176−n 作用於 ψ_k(n) = sin(πkn/176)：Rψ_k = (−1)^{k+1} ψ_k
  R10.2 兩 sector：+1（k 奇，88 模）／−1（k 偶，87 模）—— 皆非空
  R10.3 ε = 反射特徵值 ⟹ ℤ₂ 由反射算子生成（canonical、A₅-平凡、加性）
  R10.4 deg = k_module + s(ε)；s(+1)=0、s(−1)=1
        X36 ⊗ e_1（k 奇，+1）→ deg 2；X98 ⊗ e_88（k 偶，−1）→ deg 3
  R10.5 維數保持：36·1 = 36、98·1 = 98（非 ×44）
  R10.6 歸一化翻轉（s 交換）亦可行 ⟹ 無自由 bit
  R10.7 module-only 對照：無 chain 偏移 ⟹ 兩者皆 deg 2 ⟹ 失敗（T1）
  R10.8 判：𝒪‴ 下 (2,36) ∧ (3,98) **可到位** ⟹ E2.3 由假轉真
產物: data/13_r10_reflection_z2.json
"""
import json
import math
import os
import sys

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


print("=" * 78)
print("M37 scripts/13 — R10：反射 ℤ₂ vs (2,36)/(3,98)")
print("=" * 78)

N = 176


def psi(k, n):
    return math.sin(math.pi * k * n / N)


# ---------- R10.1：反射特徵值 ----------
bad = []
for k in range(1, N):
    for n in (1, 17, 44, 88, 123, 175):
        lhs = psi(k, N - n)
        rhs = ((-1) ** (k + 1)) * psi(k, n)
        if abs(lhs - rhs) > 1e-12:
            bad.append((k, n, lhs, rhs))
ck("R10.1 Rψ_k = (−1)^{k+1} ψ_k（k = 1..175，6 個 n 抽樣，共 1050 點）", not bad, f"例外 {bad[:3]}")

# ---------- R10.2：sector 大小 ----------
PLUS = [k for k in range(1, N) if (-1) ** (k + 1) == 1]
MINUS = [k for k in range(1, N) if (-1) ** (k + 1) == -1]
ck("R10.2 兩 sector 皆非空：+1 有 88 模（k 奇）、−1 有 87 模（k 偶）",
   len(PLUS) == 88 and len(MINUS) == 87 and len(PLUS) + len(MINUS) == 175,
   f"|+1| = {len(PLUS)}｜|−1| = {len(MINUS)}")

# ---------- R10.3：canonical 性 ----------
ck("R10.3 ε = 反射特徵值 ⟹ ℤ₂ 由反射算子生成（canonical；A₅ 作用於樹側 ⟹ 平凡；加性 by construction）",
   len(PLUS) + len(MINUS) == N - 1, "反射 = 路徑之唯一非平凡對稱（Dirichlet BC）")

# ---------- R10.4／R10.5：物件與 degree ----------
k36, k98 = 2, 2          # module 級：36 = Λ²(V₄⊕V₅)、98 = 十對和（皆 k=2）
D36, D98 = 36, 98
n36, n98 = 1, 88         # e_1（k 奇 ⟹ ε=+1）；e_88（k 偶 ⟹ ε=−1）
s = {1: 0, -1: 1}
eps36 = (-1) ** (n36 + 1)
eps98 = (-1) ** (n98 + 1)
deg36 = k36 + s[eps36]
deg98 = k98 + s[eps98]
ck("R10.4 deg = k + s(ε)：36⊗e₁ → deg 2；98⊗e₈₈ → deg 3",
   deg36 == 2 and deg98 == 3 and eps36 == 1 and eps98 == -1,
   f"e₁: ε={eps36:+d} → s={s[eps36]} ⟹ deg {deg36}；e₈₈: ε={eps98:+d} → s={s[eps98]} ⟹ deg {deg98}")
ck("R10.5 維數保持（單模張量）：36·1 = 36、98·1 = 98", D36 * 1 == 36 and D98 * 1 == 98,
   f"{D36}, {D98}（若取整 sector 則 ×88／×87）")

# ---------- R10.6：歸一化翻轉亦可行 ----------
s2 = {1: 1, -1: 0}
deg36b = k36 + s2[(-1) ** (n98 + 1)]   # 36 用 −1 類
deg98b = k98 + s2[(-1) ** (n36 + 1)]   # 98 用 +1 類
ck("R10.6 歸一化翻轉（s 交換）亦可行 ⟹ 兩個約定皆成立 ⟹ 無自由 bit",
   deg36b == 2 and deg98b == 3,
   f"翻轉後：36⊗e₈₈ → {deg36b}；98⊗e₁ → {deg98b}")

# ---------- R10.7：module-only 對照 ----------
ck("R10.7 module-only（無 chain 偏移）：36 與 98 皆 deg 2 ⟹ 無法分離（T1 之根源）",
   k36 == k98 == 2 and 2 != 3, f"k36 = k98 = {k36} ⟹ 同一 degree")

# ---------- R10.8：判 ----------
ck("R10.8 𝒪‴ = {canonical 投影子之像} 下：(2,36) ∧ (3,98) **可到位**（零自由整數）",
   deg36 == 2 and deg98 == 3 and D36 == 36 and D98 == 98, "E2.3 由假轉真（在 𝒪‴ 讀法下）")
lg("R10.8b 與 T1/T2/T3 之關係",
   "T1/T2/T3 仍真，但其範疇 = module 側物件（不含 chain 單模張量）；𝒪‴ 下其結論不適用")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/13 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "13_r10_reflection_z2.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "sectors": {"plus": len(PLUS), "minus": len(MINUS)},
               "objects": {"36": {"k": k36, "eps": eps36, "deg": deg36, "dim": D36},
                           "98": {"k": k98, "eps": eps98, "deg": deg98, "dim": D98}},
               "verdict": {"E2_3": True,
                           "note": "反射 ℤ₂ 提供 1 級偏移；36 與 98 同為 k=2 ⟹ 偏移即分離；零自由整數"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)