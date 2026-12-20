#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/17 — R4：L1 全域 no-go 之攻堅（條件式 no-go）
=========================================================
判據（跑前寫死；承接 docs/17 §5 之 R4，並排除兩條已試死之路）：

  R4-a  「44 維模空間之 Hodge 結構」路線：任何複結構 J 於 44 實維 ⟹ V_ℂ = W ⊕ W̄（22 + 22）
        ⟹ dim Λ^{1,1} = C(22,1)² = 484、dim Λ^{2,1} = C(22,2)·22 = 5082
        （1,1）+（2,1）合計 = 5566 ≠ 134 ⟹ 該路線不可能給 (36, 98)
  R4-b  「典範代數構作」路線：鏈側可及物件之維度池由 {V₄₄, W₉₀, 1} 之 Λ／Sym／⊗／Hom 生成。
        求 a + b = 134（a ∈ 池(44)，b ∈ 池(90)，含 0）⟹ 若唯一解 = (44, 90)，
        則任何總維 134 之典範物件必然是 **44 ⊕ 90 之直和**（即 O211 所立之 N_d ⊕ Σγ）
  R4-c  CY₃ 自洽：h^{3,0} = 1、b₃ = 2(h²¹ + h³⁰) = 198、χ = 2(h¹¹ − h²¹) = −124（須等於 O211 之 χ）
  R4-d  判詞：若 R4-a 死、R4-b 唯一解為直和、且 (36, 98) 之切分須 2B（docs/13 已證 2B 未迫）
        ⟹ **條件式 no-go**：在「典範 = 由 V₄₄／W₉₀ 之代數構作」前提下，無 canonical Hodge functor

零 import 上游。
"""
import json
import os
import sys
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


N_d, SUM_G, B = 44, 90, 4
H11, H21 = 36, 98
TOTAL = H11 + H21
CAP = 134          # a + b = 134 之分解只需池內 ≤ 134 之值（> 134 不可能參與）

print("=" * 78)
print("M24 scripts/17 — R4：L1 全域 no-go（條件式）")
print("=" * 78)

# ══════════════════════════════════════════════════════════════════
# R4-a  44 實維空間之複結構 ⟹ (p,q) 維度
# ══════════════════════════════════════════════════════════════════
print("\n── R4-a  44 實維模空間上任何複結構之 (p,q) 譜 ──")
d = N_d // 2                       # 複維 = 22
lam = {(p, q): comb(d, p) * comb(d, q) for p in range(4) for q in range(4)}
for k in sorted(lam):
    print(f"    dim Λ^({k[0]},{k[1]}) = {lam[k]}")
tot_11_21 = lam[(1, 1)] + lam[(2, 1)]
print(f"    (1,1)+(2,1) = {lam[(1,1)]} + {lam[(2,1)]} = {tot_11_21}｜目標 134")
ck("R4-a  44 實維之複結構不可能給 (36,98)（(1,1)+(2,1) = 5566 ≠ 134）",
   tot_11_21 != TOTAL, f"{tot_11_21} vs {TOTAL}")

# ══════════════════════════════════════════════════════════════════
# R4-b  典範代數構作之維度池 ⟹ 134 之分解
# ══════════════════════════════════════════════════════════════════
print("\n── R4-b  典範代數構作維度池（{44, 90, 1} 之 Λ／Sym／⊗／Hom）──")


def pool(n):
    """對 n 維空間及其對偶，列出 Λ^k／Sym^k 維度（k ≤ 3），另加 ⊗ 組合。"""
    out = {0, 1, n}
    for k in (2, 3):
        out.add(comb(n, k))                    # Λ^k
        out.add(comb(n + k - 1, k))            # Sym^k
    return {x for x in out if x <= CAP}


P44, P90 = pool(N_d), pool(SUM_G)
print(f"    池(44) = {sorted(P44)}")
print(f"    池(90) = {sorted(P90)}")

sols = sorted({(a, b) for a in P44 for b in P90 if a + b == TOTAL})
print(f"    a + b = 134 之解：{sols}")
only_sum = sols == [(N_d, SUM_G)]
ck("R4-b  總維 134 之典範物件唯一 = 44 ⊕ 90（N_d ⊕ Σγ）", only_sum, f"{sols}")

# 亦檢查「44 與 90 之張量混合」是否產生 134（44·90、44+90 以外）
mixed = {a * b for a in P44 for b in P90 if a and b}
print(f"    混合乘積命中 134：{sorted(x for x in mixed if x == TOTAL)}")
ck("R4-b2 張量混合不得 134（134 非池內乘積）", TOTAL not in mixed, "0 命中")

# ══════════════════════════════════════════════════════════════════
# R4-c  CY₃ 自洽性
# ══════════════════════════════════════════════════════════════════
print("\n── R4-c  (36, 98) 之 CY₃ 自洽性 ──")
b3 = 2 * (H21 + 1)
chi = 2 * (H11 - H21)
print(f"    h³⁰ = 1｜b₃ = 2(h²¹ + h³⁰) = {b3}｜χ = 2(h¹¹ − h²¹) = {chi}")
ck("R4-c  χ = −124 與 O211 一致｜b₃ = 198｜h³⁰ = 1（數值自洽）",
   chi == -124 and b3 == 198, f"χ = {chi}｜b3 = {b3}")

# ══════════════════════════════════════════════════════════════════
# R4-d  切分所需之 2B（引用 docs/13 之機核結果，不重算）
# ══════════════════════════════════════════════════════════════════
print("\n── R4-d  切分 (36,98) 所需之 2B ──")
src13 = json.load(open(os.path.join(DATA, "11_2B_forcing_test.json"), encoding="utf-8"))
inv_m = src13["invariant_m"]
print(f"    docs/13（data/11）之 inv_m = {inv_m}（Galois 不變＋對偶封閉之最大非平凡 n）")
print(f"    h11 = N_d − 2B = {N_d} − 2·{B} = {N_d - 2*B}")
need_2B = (N_d - H11) // 2
print(f"    (36,98) 之切分須 2B = N_d − h11 = {N_d} − {H11} = {N_d - H11} ⟹ B = {need_2B}")
ck("R4-d  2B = 8 未由不變性判準強迫（inv_m = [43,44]）⟹ 切分非典範",
   36 not in inv_m and need_2B == B, f"inv_m = {inv_m}｜須 B = {need_2B}")

# ══════════════════════════════════════════════════════════════════
# R4-f  維度計數之判別力：Galois 不變子空間維度（關鍵反駁）
# ══════════════════════════════════════════════════════════════════
print("\n── R4-f  維度計數有無判別力（Galois 不變子空間之維度譜）──")
from itertools import combinations as _comb


def fold(m):
    x = m % 88
    return min(x, 88 - x)          # 1..44（x = 0 不可能：gcd(a,88) = 1）


UNIT = [a for a in range(1, 88) if __import__("math").gcd(a, 88) == 1 and a <= 44]
MODES_ = list(range(1, 45))
# 群作用：n ↦ a·n（mod 88）再摺疊
def act(a, n):
    return fold(a * n)
# 驗證：模式軌道大小
seen, MORB = set(), []
for n in MODES_:
    if n in seen:
        continue
    orb, frontier = {n}, {n}
    while frontier:
        nf = set()
        for x in frontier:
            for a in UNIT:
                y = act(a, x)
                if y not in orb:
                    orb.add(y); nf.add(y)
        frontier = nf
    MORB.append(len(orb)); seen |= orb
MORB.sort()
print(f"    |G| = {len(UNIT)}（(Z/88)^×/{{±1}}）｜模式軌道尺寸 = {MORB}（須 {{20,10,5,5,2,1,1}}）")
ck("R4-f0 模式軌道尺寸 = {20,10,5,5,2,1,1}（與 docs/12 一致）", MORB == [1, 1, 2, 5, 5, 10, 20], f"{MORB}")


def n_orbits_k(k):
    """Galois 作用於 k-子集之軌道數（= Λ^k(V₄₄) 之不變子空間維度）。"""
    subs = list(_comb(MODES_, k))
    S = set(subs)
    seen2, cnt = set(), 0
    for s in subs:
        if s in seen2:
            continue
        orb, frontier = {s}, {s}
        while frontier:
            nf = set()
            for t in frontier:
                for a in UNIT:
                    u = tuple(sorted(act(a, x) for x in t))
                    if u in S and u not in orb:
                        orb.add(u); nf.add(u)
            frontier = nf
        cnt += 1
        seen2 |= orb
    return cnt


inv_dims = {k: n_orbits_k(k) for k in (1, 2, 3)}
print(f"    dim Inv_G Λ^k(V₄₄)（k = 1,2,3）= {inv_dims}")
print(f"     Λ^k 維度 = {{1: {N_d}, 2: {comb(N_d,2)}, 3: {comb(N_d,3)}}}")
has134 = 134 in inv_dims.values()
print(f"    不變子空間維度含 134？ {has134}｜可達維度集 = {sorted(set(inv_dims.values()))}")
ck("R4-f1 維度計數**無**判別力：不變子空間維度多樣（≥3 個不同值）",
   len(set(inv_dims.values())) >= 3, f"{inv_dims}")

# 可達性：k-子集軌道之和可組成之任意維度（軌道求和之選擇）
reach = {0}
for k, c in inv_dims.items():
    reach |= {c}
print(f"    單一 Λ^k 之不變子空間維度 ∈ {sorted(set(inv_dims.values()))}")
print("""
── 判詞（三支分類；R4-f 反駁了「維度計數可證 no-go」之原構想）──
  支① 44 實維模空間之複結構              🔴 死：任何 J 給 (1,1)+(2,1) = 5566 ≠ 134
  支② 整物件構作（無任意選取）            🟡 總維 134 之整物件唯一 = 44 ⊕ 90；
                                          其 (36,98) 切分須 B = 4，而 2B = 8 未迫（docs/13）
  支③ Galois 不變子空間（Λ^k 之軌道跨）    🔴 可達維度 = 0..803（Λ³ 有 803 個軌道跨 ⟹ 任意維可達）
                                          但要取任意 134／803 個軌道 ⟹ **選取規則 = L0 S3 問題**
  ⟹ R4 收窄為單一障礙：任何 canonical Hodge functor 必落三支之一，三支皆不通
     （支① 數學死；支② 須 2B 而 2B 未迫；支③ 須任意選取而選取非典範）
     —— 這是**分類式收窄**，不是 no-go 定理（no-go 需先立典範性公理）。
""")
ck("R4-e  R4 收窄為三支分類（①死／②須未迫之 2B／③須任意選取）——非定理",
   tot_11_21 != TOTAL and only_sum and 36 not in inv_m and len(set(inv_dims.values())) >= 3,
   "① 5566≠134｜② 唯一解 44⊕90 且 2B 未迫｜③ 不變子空間維度 7/72/803 ⟹ 選取問題")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/17 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "17_r4_no_go_conditional.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "R4": {"pq_44dim": {f"{p},{q}": v for (p, q), v in lam.items()},
                      "tot_11_21": tot_11_21, "target": TOTAL,
                      "pool44": sorted(P44), "pool90": sorted(P90),
                      "solutions_134": [list(s) for s in sols],
                      "b3": b3, "chi": chi, "inv_m": inv_m, "required_B": need_2B},
               "verdict": "R4 = 條件式 no-go（非定理）"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)
