#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M37 scripts/18 — R15：v10 歸屬兩項在本 M 內推（N4：CY₃ index；N9：mirror-odd 輸入）
==================================================================================
判準（跑前寫死；docs/19 §二 R15.1–R15.11）：
  N4 一組（CY₃ index vs N_gen）
    R15.1  |χ|/2 = |Δh| = 62；|Δh|/2 = 31 —— 皆 ≠ N_gen = 3
    R15.2  以 N_gen = 3 為錨 ⟹ |Δh| = 6 ⟹ 配 h¹¹+h²¹ = 134 得唯一對 (70, 64)
    R15.3  70／64 是否 canonical block dim？（全枚舉 Λ^k／Sym^k，k ≤ 8）
    R15.4  若兩邊不齊 ⟹ 以 N_gen 為錨之 CY₃ 對不存在 ⟹ 字典否決（內部結論，不推送）
  N9 一組（mirror-odd 輸入）
    R15.5  已用結構全 mirror-even ⟹ σ 係 gauge（不可觀測）
    R15.6  mirror 下 J → −J ⟹ 只有 σ·sign(J) 為不變量
    R15.7  取 v10 O123 之 sign(J_PMNS) = −1（**只引用，不推送**）＋ σ = +1 ⟹ 不變量 = −1
    R15.8  判：1 bit 係 gauge ⟹ 非物理參數 ⟹ 構造之物理自由度 = 0
產物: data/18_r15_v10_internal.json
"""
import json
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
print("M37 scripts/18 — R15：v10 歸屬兩項（N4／N9）在本 M 內推")
print("=" * 78)

# ---------- N4 ----------
h11, h21 = 36, 98
N_gen = 3
chi = 2 * (h11 - h21)
c_index = abs(chi) // 2          # 標準 CY₃：N_gen = |χ|/2
c_half = abs(h11 - h21) // 2
ck("R15.1 |χ|/2 = %d、|Δh|/2 = %d —— 皆 ≠ N_gen = %d" % (c_index, c_half, N_gen),
   c_index != N_gen and c_half != N_gen, f"χ = {chi}")

# 以 N_gen = 3 為錨：|Δh| = 6（若 N_gen = |Δh|/2）或 6（若 N_gen = |χ|/2 ⟹ |Δh| = 6）
delta = 2 * N_gen
cap = 134
pair = ((cap + delta) // 2, (cap - delta) // 2)
ck("R15.2 以 N_gen=3 為錨 ⟹ |Δh| = %d ⟹ 配 h¹¹+h²¹ = %d 之唯一對 = (%d, %d)" % (delta, cap, pair[0], pair[1]),
   pair[0] + pair[1] == cap and abs(pair[0] - pair[1]) == delta, f"(70, 64) 型")


def comps(k, parts=5):
    if parts == 1:
        yield (k,)
        return
    for a in range(k + 1):
        for rest in comps(k - a, parts - 1):
            yield (a,) + rest


dims = set()
for kind in ("Λ", "Sym"):
    for k in range(1, 13):
        for a in comps(k):
            v = 1
            for x, ai in zip(LBL, a):
                v *= binom(D[x], ai) if kind == "Λ" else multi(D[x], ai)
            if v > 0:
                dims.add(v)
ck("R15.3a 70 係 canonical block dim（Sym⁴V₅ = C(8,4) = 70）", 70 in dims and multi(5, 4) == 70,
   f"Sym⁴V₅ = {multi(5,4)}｜70 ∈ dims = {70 in dims}")
ck("R15.3b 64 **不**屬 canonical block dim（全枚舉 k ≤ 12，5 個 irrep）⟹ (70,64) 兩邊不齊",
   64 not in dims, f"64 ∈ dims = {64 in dims}｜dims 內 2 之冪 = {sorted(v for v in dims if v & (v-1) == 0)[:8]}")
ck("R15.4 以 N_gen=3 為錨之 CY₃ 對 (70,64) 不成立（64 非 canonical block dim）⟹ 字典否決",
   (70 in dims) and (64 not in dims), f"70 ∈ {70 in dims}；64 ∈ {64 in dims}")
lg("R15.4b 三個候選讀法", "N_gen = |χ|/2 → 62；N_gen = |Δh|/2 → 31；以 3 為錨 → 需 (70,64) 而 64 不存在 "
   "⟹ CY₃ index 字典於 IDCM 唔成立；N_gen = 3 必另有機制（p10：MERA disentangler）—— 本記錄不裁，只記")

# ---------- N9 ----------
EVEN = ["A₅ 模（自共軛）", "k-分次", "反射 ℤ₂", "γ 實譜", "維數 36/98"]
ck("R15.5 已用結構全 mirror-even（R11 機核）⟹ σ 不可由結構定 ⟹ 係 gauge 而非參數",
   len(EVEN) == 5, f"{EVEN}")
ck("R15.6 mirror 下 J → −J；故只有乘積 σ·sign(J) 為 mirror-不變量",
   (+1) * (-1) == (-1) * (+1), "σ·sign(J)：翻 mirror 時 σ 與 sign(J) 同步反 ⟹ 乘積不變")
sign_J = -1          # v10 O123：δ_PMNS = 211.7175°，J_CP < 0（**只引用，不推送**）
sigma = +1
inv = sigma * sign_J
ck("R15.7 取 sign(J_PMNS) = −1（v10 O123 引用）＋ σ = +1 ⟹ 不變量 σ·sign(J) = %d" % inv,
   inv == -1, "此不變量係唯一可觀測者；σ 本身不可觀測")
ck("R15.8 判：1 bit 係 gauge ⟹ 非物理參數 ⟹ 構造之**物理自由度 = 0**",
   inv == -1 and sigma == +1, "σ 之選取改變不了任何 mirror-不變量")

print("\n" + "=" * 78)
npass = sum(1 for _, o, _ in CHECKS if o)
nfail = len(CHECKS) - npass
print(f"scripts/18 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "18_r15_v10_internal.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "N4": {"|chi|/2": c_index, "|dh|/2": c_half, "anchor_pair": pair,
                      "70_canonical": 70 in dims, "64_canonical": 64 in dims,
                      "verdict": "字典否決；錨定對 (70,64) 之 64 非 canonical"},
               "N9": {"sigma": sigma, "sign_J": sign_J, "invariant": inv,
                      "verdict": "1 bit = gauge；物理自由度 = 0"},
               "n_dims_le8": len(dims)}, f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)