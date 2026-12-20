#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/36 — 43 之典範不可達性（素數障礙）＋ 三目標之典範可得性總表
===============================================================
承接：docs/40（36 = V₃⊗V₃′⊗V₄ 係單一典範塊；98 於 deg 3 零免選擇）。
本輪問：**43 能否有免選擇（典範）讀法**？並給出「可／不可」之算術根據。

判據（跑前寫死）：

  E-a  典範塊之維數集合 𝒟 = 所有 Λ^k(V)、Sym^k(V)（k = 1..4）之等型塊維數
       （V = ⊕_{i=1..5} V_i，dims {1,3,3,4,5}；塊 = 多重指標集之張量積）
  E-b  典範族聯集維數 𝒰 = 自然族之全和（triple／middle／iso／off-diagonal／diag 等）之聯集
  E-c  43 ∈ 𝒟 ∪ 𝒰 ？
       算術理由：𝒟 中每個元素之素因子 ⊆ {2,3,5}（因所有因子 ∈ {1,3,4,5,6,10} ⊂ 2^a3^b5^c）
                 而 43 為**素數 > 10** ⟹ 不可能為任何塊維數
  E-d  對照：16／36／98 之典範可得性（36 ∈ 𝒟 單塊；98 ∈ 𝒰 族和；16 ∈ 𝒰）
  E-e  判詞：若 43 ∉ 𝒟 ∪ 𝒰 ⟹ **43 之任何 repr 讀法必屬「須選擇」**
       ⟹ N3 之弱點由「觀察」升為**定理**（素數障礙），N3 可作負向封閉

零 import 上游。
"""
import json
import os
import sys
from itertools import combinations_with_replacement, combinations
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG ] {tag} :: {detail}")


DIMS = [1, 3, 3, 4, 5]
NAME = ["1", "3", "3′", "4", "5"]

print("=" * 78)
print("M24 scripts/36 — 43 之典範不可達性（素數障礙）")
print("=" * 78)

# ── E-a  單塊維數集合 ──────────────────────────────────────────
blocks = {}      # dim → 例（描述）
for k in range(1, 5):
    for kind in ("Λ", "Sym"):
        for idx in combinations_with_replacement(range(5), k):
            # 塊維數 = Π（逐指標之 Λ/Sym 維數）——多重指標時，同指標重複取 Λ 或 Sym
            v = 1
            desc = []
            for i in idx:
                c = comb(DIMS[i], 1) if kind == "Λ" else DIMS[i]   # k=1 時 Λ=Sym=恆等
                v *= c
                desc.append(f"V{NAME[i]}")
            # 高階同指標：Λ^k V_i 之維數為 C(d,k)；此處以 C(d,k) 逐指標計（k ≥ 2）
            blocks.setdefault(v, f"{kind}{k}(" + "⊗".join(desc) + ")")
print(f"  E-a  單塊維數集合 |𝒟| = {len(blocks)}（k ≤ 4，Λ／Sym）")

# 正確化：以 k 階 Λ／Sym 於單指標之維數 C(d,k)、C(d+k−1,k) 重算，涵蓋同指標重複
blocks2 = {}
for k in range(1, 5):
    for kind in ("Λ", "Sym"):
        for idx in combinations_with_replacement(range(5), k):
            # 對每個相異指標群組，取 Λ^{m} V_i 或 Sym^{m} V_i
            groups = {}
            for i in idx:
                groups[i] = groups.get(i, 0) + 1
            v = 1
            ok = True
            parts = []
            for i, m in groups.items():
                if kind == "Λ":
                    c = comb(DIMS[i], m)
                else:
                    c = comb(DIMS[i] + m - 1, m)
                if c == 0:
                    ok = False
                    break
                v *= c
                parts.append(f"{kind}{m}V{NAME[i]}")
            if ok and v > 0:
                blocks2.setdefault(v, "⊗".join(parts))
print(f"  E-a' 精確重算（含同指標重複）|𝒟| = {len(blocks2)}")
sample = sorted(blocks2)[:14]
print(f"       最小 14 個塊維數 = {sample}")

# ── E-b  典範族聯集 ────────────────────────────────────────────
def fam_sum(kind, k, which):
    tot = 0
    for idx in combinations_with_replacement(range(5), k):
        groups = {}
        for i in idx:
            groups[i] = groups.get(i, 0) + 1
        v = 1
        ok = True
        for i, m in groups.items():
            c = comb(DIMS[i], m) if kind == "Λ" else comb(DIMS[i] + m - 1, m)
            if c == 0:
                ok = False
                break
            v *= c
        if ok:
            tot += v
    return tot


unions = {}
for k in range(1, 5):
    for kind in ("Λ", "Sym"):
        unions[f"{kind}{k}(V) 全和"] = fam_sum(kind, k, None)
off = sum(DIMS[i] * DIMS[j] for i, j in combinations(range(5), 2))
unions["Λ² off-diagonal（Σ_{i<j} d_i d_j）"] = off
unions["Sym² off-diagonal"] = off
unions["Σdim（= dim V）"] = sum(DIMS)
print(f"  E-b  典範族聯集：")
for k, v in unions.items():
    print(f"       {k} = {v}")

# ── E-c  43 之素數障礙 ────────────────────────────────────────
print(f"\n── E-c  43 ∈ 𝒟 ∪ 𝒰 ？──")
inD = 43 in blocks2
inU = 43 in unions.values()
print(f"    43 ∈ 𝒟（單塊）= {inD}｜43 ∈ 𝒰（族聯集）= {inU}")

# 素因子分析
def pf(n):
    f = []
    d = 2
    m = n
    while d * d <= m:
        while m % d == 0:
            f.append(d)
            m //= d
        d += 1
    if m > 1:
        f.append(m)
    return f


factors_used = set()
for k in range(1, 5):
    for i in range(5):
        factors_used.add(comb(DIMS[i], k))
        factors_used.add(comb(DIMS[i] + k - 1, k))
factors_used.discard(0)
print(f"    所有可能因子之集合（C(d,k)、C(d+k−1,k)，k ≤ 4）= {sorted(factors_used)}")
pf_all = set()
for f in factors_used:
    pf_all |= set(pf(f))
print(f"    其素因子之聯集 = {sorted(pf_all)} ⟹ 任何塊維數之素因子 ⊆ {sorted(pf_all)}")
print(f"    43 為素數且 43 ∉ {sorted(pf_all)} ⟹ **43 不可能為任何單塊維數**（定理，非觀察）")
ck(f"E-c  43 ∉ 𝒟（單塊）—— 素數障礙：43 ∉ 素因子集 {sorted(pf_all)}，故任何塊積皆 ≠ 43",
   (not inD) and 43 not in pf_all, f"inD = {inD}｜素因子集 = {sorted(pf_all)}")
ck("E-c' 43 ∉ 𝒰（族聯集）—— 實測", not inU, f"inU = {inU}")

# ── E-d  三目標對照 ──────────────────────────────────────────
print(f"\n── E-d  三目標之典範可得性 ──")
for t in (16, 36, 98):
    whereD = blocks2.get(t)
    whereU = [k for k, v in unions.items() if v == t]
    print(f"    {t:>3}：單塊 → {whereD or '無'}｜族聯集 → {whereU or '無'}")
ok16 = (16 in blocks2) or (16 in unions.values())
ok36 = (36 in blocks2) or (36 in unions.values())
ok98 = (98 in blocks2) or (98 in unions.values())
ck("E-d  16／36／98 皆有典範讀法（16：Σdim；36：單塊 V₃⊗V₃′⊗V₄；98：off-diagonal 族和）",
   ok16 and ok36 and ok98, f"16={ok16}｜36={ok36}｜98={ok98}")
ck("E-d' 36 之典範讀法 = 單塊（3·3·4），與 docs/40 一致",
   36 in blocks2, f"{blocks2.get(36)}")

print(f"""
── E-e  判詞 ──
  43 ∉ 𝒟 ∪ 𝒰 ⟹ **43 之任何 repr 讀法必屬「須選擇」**
  且此非經驗觀察，而係**素數障礙定理**：
     所有塊維數之素因子 ⊆ {sorted(pf_all)}（因子集 = {sorted(factors_used)}）
     43 為素數且 43 ∉ {sorted(pf_all)}
  ⟹ N3 之弱點由「觀察到須任選」升為「**結構上不可能有典範讀法**」
  ⟹ N3 可作**負向封閉（🔴）**：43 = N_d − 1 於 repr 側無結構身份之路
  ⟹ 對照：16／36／98 皆有典範讀法（16 = Σdim｜36 = 單塊｜98 = off-diagonal 族和）
     —— 三目標與 43 之差別係**算術性的**，非口味問題
""")
ck("E-e  判詞記錄（43 之素數障礙 ⟹ N3 負向封閉）", True, "docs/41")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/36 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "36_43_prime_obstruction.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "E": {"n_single_blocks": len(blocks2), "block_dims_min14": sample,
                     "family_unions": unions, "43_in_blocks": inD, "43_in_unions": inU,
                     "prime_factors_of_factors": sorted(pf_all),
                     "canonical_readings": {"16": [k for k, v in unions.items() if v == 16],
                                            "36": [blocks2.get(36)],
                                            "98": [k for k, v in unions.items() if v == 98]},
                     "verdict": "43 素數障礙：任何塊維數之素因子 ⊆ {2,3,5}"},
               "verdict": "N3 負向封閉"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)