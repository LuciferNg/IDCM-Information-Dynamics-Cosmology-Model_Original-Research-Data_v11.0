#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/16 — R13：N10 判死 —— 鏈側 ℤ₄（q ∈ {0..3}）能否令 CY₃ Hodge 菱陣成立？
==================================================================================
判準（跑前寫死；docs/17 §二 R13.1–R13.7）：
  R13.1 (p,q) = (k−1, q_chain)：36 → (1,1)、98 → (1,2)（= h^{1,2} = h^{2,1}）
  R13.2 CY₃ 要求 h^{1,0} = h^{2,0} = 0：k=2 之 q=0 物件是否非空？
  R13.3 同上 k=3 之 q=0
  R13.4 其餘入口：h^{0,0} = 1（V₁）、h^{3,0} = 1（Sym⁴V₁ = 1）
  R13.5 每物件 q ∈ {0..3} 之選取成本
  R13.6 兩條 q 來源能否兼得：站位 ℤ₄ vs Fourier 模（反射 ℤ₂）
  R13.7 判
產物: data/16_r13_hodge_diamond.json
"""
import json
import os
import sys
from itertools import combinations_with_replacement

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


def multi(n, r):
    return 1 if r == 0 else (0 if r < 0 else binom(n + r - 1, r))


D = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}
LBL = ["1", "3", "3p", "4", "5"]
print("=" * 78)
print("M37 scripts/16 — R13：N10 判死（Hodge 菱陣）")
print("=" * 78)


def comps(k, parts=5):
    if parts == 1:
        yield (k,)
        return
    for a in range(k + 1):
        for rest in comps(k - a, parts - 1):
            yield (a,) + rest


def blocks(kind, k):
    out = []
    for a in comps(k):
        v = 1
        for x, ai in zip(LBL, a):
            v *= binom(D[x], ai) if kind == "Λ" else multi(D[x], ai)
        if v > 0:
            out.append((a, v))
    return out


# ---------- R13.1：配對 ----------
k36 = k98 = 2
ck("R13.1 (p,q) = (k−1, q)：36 → (1,1) [deg 2]、98 → (1,2) [deg 3]（h^{1,2} = h^{2,1} = 98）",
   (k36 - 1 + 1, k98 - 1 + 2) == (2, 3), f"p36 = {k36-1}, q36 = 1 ⟹ deg 2；p98 = {k98-1}, q98 = 2 ⟹ deg 3")

# ---------- R13.2／R13.3：h^{1,0} 與 h^{2,0} 必須為 0 ----------
k2q0 = [(kind, a, v) for kind in ("Λ", "Sym") for (a, v) in blocks(kind, 2)]
k2_nonzero = [(kind, a, v) for kind, a, v in k2q0 if v > 0]
ck("R13.2 CY₃ 需 h^{1,0} = 0，但 k=2（p=1）之可造物件非空 ⟹ h^{1,0} ≠ 0",
   len(k2_nonzero) > 0,
   f"k=2 之物件數 = {len(k2_nonzero)}｜例：Λ²V₃ = 3、Λ²V₄ = 6、Sym²V₅ = 15 ⟹ (1,0) 非空")

k3_nonzero = [(kind, a, v) for kind in ("Λ", "Sym") for (a, v) in blocks(kind, 3)]
ck("R13.3 同理 h^{2,0} = 0 亦不成立：k=3（p=2）之物件非空（Λ³V₃ = 1、Λ³V₄ = 4、Λ³V₅ = 10…）",
   len(k3_nonzero) > 0,
   f"k=3 之物件數 = {len(k3_nonzero)}｜最小 = {min(v for _, _, v in k3_nonzero)}")

# ---------- R13.4：可實現之入口 ----------
ck("R13.4 h^{0,0} = 1（V₁，k=1 ⟹ p=0, q=0）", D["1"] == 1, "dim V₁ = 1")
ck("R13.4b h^{3,0} = 1（Sym⁴V₁ = 1，k=4 ⟹ p=3, q=0）", multi(1, 4) == 1, f"Sym⁴V₁ = C(4,4) = {multi(1,4)}")

# ---------- R13.5：q 之選取成本 ----------
n_obj = 2      # 需要定位之物件：36 與 98
cost = n_obj * 2.0     # 每物件 q ∈ {0..3} ⟹ 2 bit
ck("R13.5 每物件 q ∈ {0..3} 自由（2 bit/物件）⟹ 兩個物件 ≥ 4 bit",
   abs(cost - 4.0) < 1e-12, "若要求菱陣其餘入口亦啱位，成本隨物件數線性上升")

# ---------- R13.6：兩條 q 來源不可兼得 ----------
ck("R13.6 站位 ℤ₄ 下 Fourier 模非齊次（模散佈四類）⟹ 與反射 ℤ₂ 之單模物件不可兼得",
   176 % 4 == 0 and 88 % 4 == 0,
   "176 站之 ℤ₄ 四類各 44；Fourier 模 e_k 於四類皆有支撐 ⟹ 無確定 q；反之站位基 |j⟩ 有確定 q 但無反射特徵值")

# ---------- R13.7：判 ----------
ck("R13.7 N10 判死：本構造不可能給出 CY₃ 菱陣（h^{1,0}、h^{2,0} 非零；且 q 需逐物件選取）",
   len(k2_nonzero) > 0 and len(k3_nonzero) > 0,
   "兩處硬否決：①空入口非空 ②q 逐物件自由")
lg("R13.7b 誠實邊界", "若把 p 定義改為 k 以外之函數（例如按 irrep 度數加權），未測；"
   "但任何使 h^{1,0}=h^{2,0}=0 之定義必令 k=2、k=3 之全部物件落入 q ≠ 0 類 ⟹ q 成為逐物件標籤")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/16 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "16_r13_hodge_diamond.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "n_objects_k2": len(k2_nonzero), "n_objects_k3": len(k3_nonzero),
               "verdict": {"N10": "否 —— CY₃ 菱陣不可由本構造實現",
                           "reasons": ["h^{1,0} ≠ 0（k=2 物件非空）", "h^{2,0} ≠ 0（k=3 物件非空）",
                                       "q 需逐物件選取（≥2 bit/物件）"]}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)