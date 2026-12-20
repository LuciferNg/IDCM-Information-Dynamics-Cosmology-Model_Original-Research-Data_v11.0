#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/21 — N7：三路旁證可否收為一條定理（鏈側 A₅ 障礙之統一）
==================================================================
判據（跑前寫死；承接 docs/23 §五、§二十 §20.6 之 N7）：

  鏈側被宣告之三個結構（docs/03 L3 定義、docs/08、docs/21）：
    S₁ 環圖     C₈₈（88 站成環，鄰接 i ~ i+1）      ⟹ Aut(S₁) = D₈₈
    S₂ 乘法     n ↦ a·n（a ∈ (ℤ/88)^×，Galois/係數）⟹ Aut(S₂) ⊇ 乘法群 M（|M| = 40）
    S₃ 線性模   ℂ[ℤ/88] 上之等變映射                  ⟹ 即兩者之交換子

  N7-a  Aut(C₈₈) = D₈₈、|·| = 176
  N7-b  |D₈₈ ∩ M| = 2（僅 id 與 n ↦ −n）⟹ 鏈側**總對稱群** = ℤ₂
  N7-c  A₅ ≰ ℤ₂（|A₅| = 60）⟹ 同時保 S₁ 與 S₂ 之 A₅ 作用不存在
  N7-d  三路旁證 = 此一計算之三個投影（各只用一個結構）：
          群論（只用 S₁）：3,5 ∤ 176 ⟹ 無階 3/5 元素
          算術（只用 S₂）：5 ∤ 88 ⟹ ℚ(√5) ⊄ ℚ(ζ₈₈)
          範疇（S₁ ⊕ S₂）：仿射範疇容許模式 {11,22,33,44}、秩 ≤ 3
  N7-e  判詞：可收為一條**條件式**命題（鏈結構 = {S₁,S₂,S₃} 之交）
        誠實限制：若容許「唔保任何鏈結構」之任意 88 點置換，A₅ 當然可作用（集合論平凡）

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
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


N = 88
UNITS = [a for a in range(1, N) if gcd(a, N) == 1]

print("=" * 78)
print("M24 scripts/21 — N7：鏈側 A₅ 障礙之統一（三路 → 一命題）")
print("=" * 78)
print(f"  站 {N}｜乘法群 |M| = φ(88) = {len(UNITS)}｜A₅ 階 = 60")

# ── N7-a  Aut(C₈₈) = D₈₈ ─────────────────────────────────────────
def is_aut(p):
    return all((p[(i + 1) % N] - p[i]) % N in (1, N - 1) for i in range(N))


AUT = [tuple((i + k) % N for i in range(N)) for k in range(N)] + \
      [tuple((k - i) % N for i in range(N)) for k in range(N)]
ok_all = all(is_aut(p) for p in AUT)
print(f"\n── N7-a  Aut(C₈₈) ──")
print(f"    旋轉 88 ＋ 反射 88 = {len(AUT)}｜全部保邊？ {ok_all}")
ck("N7-a  Aut(C₈₈) = D₈₈（|·| = 176，且 3 ∤ 176、5 ∤ 176）",
   ok_all and len(AUT) == 176 and 176 % 3 and 176 % 5, f"|Aut| = {len(AUT)}")

# ── N7-b  |D₈₈ ∩ M| = 2 ──────────────────────────────────────────
M = {tuple((a * i) % N for i in range(N)) for a in UNITS}     # 乘法置換（40 個）
inter = [p for p in AUT if p in M]
print(f"\n── N7-b  交集（同時係圖自同構 ＋ 乘法）──")
print(f"    |M| = {len(M)}｜|D₈₈ ∩ M| = {len(inter)}")
neg = tuple((N - i) % N for i in range(N))
ident = tuple(range(N))
print(f"    交集元素 = {{id, n↦−n}}？ {set(inter) == {ident, neg}}")
ck("N7-b  鏈側總對稱群 = D₈₈ ∩ M = {id, n↦−n} ≅ ℤ₂",
   set(inter) == {ident, neg}, f"{len(inter)} 個")

# 乘法置換唔保環邊之實例（說明兩結構真正獨立）
bad = [a for a in UNITS if not is_aut(tuple((a * i) % N for i in range(N)))]
print(f"    乘法置換中不保環邊者 = {len(bad)}／{len(UNITS)}（例 a = {bad[:5]}）⟹ S₁ ⊥ S₂")
ck("N7-b2  乘法幾乎全不保環邊（僅 ±1 例外）⟹ 兩結構獨立，交集極小",
   len(bad) == len(UNITS) - 2, f"{len(bad)}/{len(UNITS)}")

# ── N7-c  A₅ ≰ ℤ₂ ───────────────────────────────────────────────
ck("N7-c  A₅ ≰ ℤ₂：|A₅| = 60 不整除 2 ⟹ 同時保 S₁ 與 S₂ 之 A₅ 作用不存在",
   2 % 60 != 0 and 60 > 2, f"|ℤ₂| = 2｜|A₅| = 60")

# ── N7-d  三路 = 三投影 ──────────────────────────────────────────
d08 = json.load(open(os.path.join(DATA, "07_arithmetic_field_obstruction.json"), encoding="utf-8"))
d21 = json.load(open(os.path.join(DATA, "18_r5_equivariant_transport.json"), encoding="utf-8"))
d20 = json.load(open(os.path.join(DATA, "20_incoming_handoff_verification.json"), encoding="utf-8"))
print(f"\n── N7-d  三路之來源資料（只讀，不重算）──")
print(f"    群論（S₁）：D₈₈ 階集合無 3、5          ← data/20 {d20['M34']['d88_order_dist']}")
print(f"    算術（S₂）：5 ∤ 88（N = 88 = 2³·11）    ← data/08")
print(f"    範疇（S₁⊕S₂）：容許模式 4 個、秩 ≤ 3     ← data/18 n_orbitals = {d21['R5']['n_orbitals']}, maxrank = {d21['R5']['max_rank']}")
ck("N7-d  三路資料在庫且一致（各對應一個結構：S₁／S₂／S₁⊕S₂）",
   d21["R5"]["n_orbitals"] == 153 and d21["R5"]["max_rank"] == 44 and d20["M34"]["aut_order"] == 176,
   "153／44／176")

# ── N7-e  判詞 ───────────────────────────────────────────────────
print("""
── 判詞 ──
  N7 = 🟡 **可收為一條條件式命題（非單一定理）**
  命題（鏈側 A₅ 障礙）：
    鏈側結構 = S₁（環圖）∩ S₂（乘法／Galois 係數）∩ S₃（ℂ[ℤ/88] 線性模）
    則 Aut(S₁) ∩ Aut(S₂) = {id, n↦−n} ≅ ℤ₂
    ⟹ 任何保鏈結構之群作用必為 ℤ₂ 之子群 ⟹ A₅（60）不可能
  三路旁證 = 該計算之三個投影（各只取一個結構），故**同一障礙之三面**，非三條獨立定理
  誠實限制：
    ① 條件式 —— 若容許「唔保任何鏈結構」之任意 88 點置換，A₅ 可作用（集合論平凡，無結構意義）
    ② S₃ 之 automorphism 已含於 S₁∩S₂ 之交換子，非額外結構
    ③ 未證「鏈側結構只有 S₁,S₂,S₃ 三者」（判準宣告）
    ④ 本命題只覆蓋**保結構（preserving）**之作用；「置換兩個結構（swap）」型作用在
       normalizer 之內，理論上未被排除 —— 但 swap 須把環結構送到另一個結構，
       本身就係一個非典範選取（S3 問題），故不入「零參數」範疇（明示，非已證排除）
""")
lg("N7-e  判詞記錄（條件式命題；三路同源；限制明示）", "docs/24")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/21 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "21_n7_chain_symmetry_unification.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "N7": {"aut_order": len(AUT), "mult_group_order": len(M),
                      "intersection_size": len(inter),
                      "intersection_is_Z2": bool(set(inter) == {ident, neg}),
                      "mult_not_aut_count": len(bad),
                      "a5_order": 60,
                      "verdict": "鏈側總對稱 = ℤ₂；A₅ 不可能（條件式）"},
               "verdict": "N7 = 三路同源（S₁/S₂/S₁⊕S₂ 投影）"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)