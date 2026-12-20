#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/22 — N7b：封 N7 之 swap 缺口（A₅ ⊆ N(M) 不可能）
============================================================
判據（跑前寫死；承接 docs/24 §六 限制②「swap 型（normalizer 內）未排除」）：

  N7b-a  M = (ℤ/88)^× 之結構：(ℤ/2)³ × ℤ/5（階 40）—— 以 2-torsion 與 5-part 機核
  N7b-b  |Aut(M)| = |GL(3,2)| × |Aut(ℤ/5)| = 168 × 4 = 672
         ⟹ 60 ∤ 672 且 5 ∤ 672 ⟹ 任何 hom A₅ → Aut(M) 必為平凡（A₅ 單純）
  N7b-c  故 A₅ ⊆ N(M) ⟹ A₅ ⊆ C(M)（中心化子）
         C(M) = Π_orbits（各 orbit 之有效群，regular）⟹ 每個因子皆 M 之商 ⟹ 阿貝爾
         ⟹ C(M) 阿貝爾 ⟹ A₅（非阿貝爾）⊆ C(M) 不可能
  N7b-d  ⟹ **A₅ ⊆ N(M) 不可能** ⟹ 「把乘法結構換成等價結構」之 loophole 封閉
  N7b-e  環結構之「up to iso」讀法：任何置換把 C₈₈ 送到另一 Hamilton 環
         ⟹ N(D₈₈) = S₈₈ ⟹ 該讀法**無約束力**（唔算保結構）
  N7b-f  判詞：N7 由 🟡（swap 未排除）升為 **✅ 條件式完備**（在宣告結構內）

零 import 上游。
"""
import json
import os
import sys
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def lg(tag, detail=""):
    """[LOG] 只印不計 —— 判詞／敘述行，不入 CHECKS、不入 PASS 水位"""
    print(f"[LOG ] {tag} :: {detail}")


def ck(tag, cond, detail=""):
    print(f"{'PASS' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


N = 88
def o(a):                      # 單位乘法（mod 88）
    return lambda x: (a * x) % N


UNITS = [a for a in range(1, N) if gcd(a, N) == 1]
print("=" * 78)
print("M24 scripts/22 — N7b：A₅ ⊆ N(M) 不可能（swap 缺口封閉）")
print("=" * 78)
print(f"  |M| = φ(88) = {len(UNITS)}")

# ── N7b-a  M 之結構 ─────────────────────────────────────────────
def order_of(a):
    x, k = a % N, 1
    while x != 1:
        x = (x * a) % N
        k += 1
    return k


ODIST = {}
for a in UNITS:
    k = order_of(a)
    ODIST[k] = ODIST.get(k, 0) + 1
T2 = [a for a in UNITS if order_of(a) == 2]
T5 = [a for a in UNITS if order_of(a) == 5]
print(f"\n── N7b-a  M 之結構 ──")
print(f"    階分佈 = {dict(sorted(ODIST.items()))}｜非單位階2 = {len(T2)}｜階5 = {len(T5)}")
ck("N7b-a  M ≅ (ℤ/2)³ × ℤ/5（階分佈 1:1／2:7／5:4／10:28，總 40）",
   ODIST == {1: 1, 2: 7, 5: 4, 10: 28} and len(UNITS) == 40,
   f"{dict(sorted(ODIST.items()))}")

# ── N7b-b  |Aut(M)| = |GL(3,2)| × |Aut(ℤ/5)| ────────────────────
# 有序基底數（F₂ 上 3 維）：7 個非零向量選第一、6 個不在其 span 選第二、4 個選第三
def span_over_F2(gens):
    S = {1}
    frontier = {1}
    while frontier:
        nf = set()
        for x in frontier:
            for g in gens:
                y = (x * g) % N
                if y not in S:
                    S.add(y); nf.add(y)
        frontier = nf
    return S


cnt = 0
for b1 in T2:
    for b2 in T2:
        S2 = span_over_F2([b1, b2])
        if b2 in span_over_F2([b1]):
            continue
        for b3 in T2:
            if b3 in S2:
                continue
            if len(span_over_F2([b1, b2, b3])) == 8:
                cnt += 1
gl32 = cnt
autM = gl32 * len(T5)
print(f"\n── N7b-b  |Aut(M)| ──")
print(f"    有序 F₂-基底數 = {gl32}（公式 7·6·4 = 168）｜|Aut(ℤ/5)| = {len(T5)}")
print(f"    |Aut(M)| = {gl32} × {len(T5)} = {autM}｜60 ∤ {autM}？ {autM % 60 != 0}｜5 ∤？ {autM % 5 != 0}")
ck("N7b-b  |Aut(M)| = 672 且 60 ∤ 672、5 ∤ 672 ⟹ hom A₅ → Aut(M) 必平凡",
   gl32 == 168 and autM == 672 and autM % 60 != 0 and autM % 5 != 0, f"{autM}")

# ── N7b-c  C(M) 之階與阿貝爾性 ──────────────────────────────────
print(f"\n── N7b-c  M 於 ℤ/88 上之軌道（有效群階）──")
orbs, seen = [], set()
for x in range(N):
    if x in seen:
        continue
    orb, frontier = {x}, {x}
    while frontier:
        nf = set()
        for y in frontier:
            for a in UNITS:
                z = (a * y) % N
                if z not in orb:
                    orb.add(z); nf.add(z)
        frontier = nf
    # 有效群 = M / kernel（kernel = 固定 orbit 全部點之 a；orbit 為傳遞 ⟹ 固定一點即可）
    rep = min(orb)
    kern = [a for a in UNITS if (a * rep) % N == rep]
    eff = len(UNITS) // len(kern)
    orbs.append({"rep": rep, "size": len(orb), "kernel": len(kern), "eff": eff})
    seen |= orb
for r in orbs:
    print(f"    orbit rep={r['rep']:>2} size={r['size']:>2} |kernel|={r['kernel']:>2} 有效群階={r['eff']:>2}")
corder = 1
for r in orbs:
    corder *= r["eff"]
print(f"    ⟹ |C(M)| = Π 有效群階 = {corder}")
all_regular = all(r["size"] == r["eff"] for r in orbs)
ck("N7b-c  所有 orbit 皆 regular（size = 有效群階）⟹ C(M) = Π（M 之商）⟹ 阿貝爾",
   all_regular, f"|C(M)| = {corder}｜60 ∤ {corder}？ {corder % 60 != 0}")

# ── N7b-d  結論：A₅ ⊆ N(M) 不可能 ───────────────────────────────
print(f"""
── N7b-d  推論鏈 ──
  A₅ ⊆ N(M) ⟹ 共軛給 A₅ → Aut(M)（階 {autM}，60 ∤）⟹ 平凡（A₅ 單純）
  ⟹ A₅ ⊆ C(M)（阿貝爾，階 {corder}）⟹ A₅ 阿貝爾 ⟹ 矛盾
  ⟹ **A₅ ⊆ N(M) 不可能**（swap 缺口封閉）
""")
ck("N7b-d  A₅ ⊆ N(M) 不可能（平凡作用 ＋ C(M) 阿貝爾 兩重矛盾）",
   autM % 60 != 0 and all_regular, f"Aut(M) = {autM}｜C(M) = {corder}")

# ── N7b-e  環結構「up to iso」讀法無約束力 ─────────────────────
print("""── N7b-e  環結構「up to iso」──
  任何置換 p 把 C₈₈ 之邊集送到另一 Hamilton 環 p(E)；C₈₈ 在 88 點上係唯一 88-環
  ⟹ N(D₈₈) = S₈₈ ⟹ 「保環結構 up to iso」對任何群作用皆成立 ⟹ **無約束力**
  ⟹ 有意義之「保環結構」只能是「保 E」⟹ ⊆ D₈₈（|176|，N7-a 已封）
""")
lg("N7b-e  「up to iso」讀法無約束力（N(D₈₈) = S₈₈）⟹ 只剩保 E 之讀法，已封", "論證性（非機核）")

# ── N7b-f  判詞 ─────────────────────────────────────────────────
print("""── 判詞 ──
  N7 = ✅ **條件式完備**（在宣告結構 {E, M} 內）：
    · 保 E ⟹ ⊆ D₈₈（|176|，A₅ ≰）
    · 保 M up to iso ⟹ ⊆ N(M)（A₅ ≰，本輪封）
    · 兩者皆不保 ⟹ 不屬零參數範疇（無結構可言）
  ⟹ docs/24 §六 限制② 之 swap 缺口**已封**；餘下僅「鏈側結構之宣告窮盡性」（判準，非可算）
""")
lg("N7b-f  判詞：N7 由 🟡 升為 ✅（條件式完備）", "docs/25")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/22 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "22_n7b_normalizer_closure.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "N7b": {"torsion2": len(T2), "order5": len(T5), "gl32": gl32, "autM": autM,
                       "orbits": orbs, "centralizer_order": corder,
                       "all_regular": all_regular,
                       "verdict": "A₅ ⊆ N(M) 不可能 ⟹ swap 缺口封閉；N7 ✅ 條件式完備"},
               "verdict": "N7 升 ✅（宣告結構 {E,M} 內完備）"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)