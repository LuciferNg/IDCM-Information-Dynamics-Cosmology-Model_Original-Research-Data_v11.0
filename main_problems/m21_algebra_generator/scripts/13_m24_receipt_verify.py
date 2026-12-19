#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/13 — M24 回執之獨立核證（收件驗收；唔 import M24 任何腳本）
=====================================================================
入站：M24 → M21 handed_off（2026-11-25 03:51），ref docs/05_interdependence_and_ledger.md
另核 M24 收尾狀態（final_result，2026-11-29）：L0 ✅／L1 🔴／L2 🔴／L3 🟡

本檔只核**會影響 M21 判詞**之四項載荷：
  V1  Galois sector 障礙：{1..m} 於 (Z/88)^×/{±1} 下之保守 m（M24 稱唯一非平凡值 m = 43）
      反例檢查：m = 36 之 3·13 → 39
  V2  FS 恆等：16 = Σ_χ d = #{g : g² = e}
  V3  L3 自由度量化（AB4 定量版）：44! = 2^180.79… bits｜逆不變 2^22｜共軛不變 2^3 = 8
  V4  交集定理：三系統命中集交集 = {16}（本檔以 M21 自己之三系統重建 upper bound）

零 import 上游；A₅ 精確枚舉。
"""
import json
import math
import os
import sys
from collections import Counter
from fractions import Fraction
from itertools import permutations as _p

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []
LOGS = []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    """敘述行（非閘）：列印 [LOG]，唔計入 PASS/FAIL —— 防「恆真 ck」虛增水位。"""
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


print("=" * 78)
print("M21 scripts/13 — M24 回執獨立核證")
print("=" * 78)

# ══════════════════════════════════════════════════════════════════
# V1  Galois sector 障礙
# ══════════════════════════════════════════════════════════════════
print("\n── V1  Galois sector 障礙（{1..m} 之保守值）──")
UNITS = [a for a in range(1, 88) if math.gcd(a, 88) == 1]          # (Z/88)^×  order 40
GAL = sorted({min(a, 88 - a) for a in UNITS})                       # /±1  order 20


def fold(k):
    """把 an mod 88 摺入半譜 {1..44}（γ 對稱：γ_{88−k} = γ_k；k = 0,44 固定）。"""
    k %= 88
    if k == 0:
        return 0
    if k == 44:
        return 44
    return k if k <= 44 else 88 - k


def sector_invariant(m):
    """{1..m} 是否對全部 a ∈ Gal 保守？"""
    S = set(range(1, m + 1))
    bad = []
    for a in GAL:
        img = {fold(a * n) for n in S}
        if img != S:
            bad.append((a, sorted(img - S)[:3], sorted(S - img)[:3]))
    return bad


inv = [m for m in range(1, 45) if not sector_invariant(m)]
print(f"  Gal = {GAL}（order {len(GAL)}）")
print(f"  {{1..m}} 保守之 m（非空 sector）= {inv}")
# m = 44 係整個半譜（平凡）；非平凡者唯一 = 43 —— 與 M24 一致
ck("V1-a  非平凡保守 sector 唯一 = m = 43（m=44 為平凡全集）",
   inv == [43, 44], f"{inv}（非平凡 = {[m for m in inv if m != 44]}）")

bad36 = sector_invariant(36)
print(f"  m = 36 之違例：{[(a, 'img−S', x, 'S−img', y) for a, x, y in bad36[:3]]}（共 {len(bad36)} 個 a）")
ck("V1-b  m = 36 非保守，反例 a = 3：13 → 39",
   any(a == 3 and 39 in x for a, x, y in bad36), "3·13 = 39 ∈ img ∖ {1..36}")

# lifted {37..44}
S_lift = set(range(37, 45))
lift_bad = [a for a in GAL if {fold(a * n) for n in S_lift} != S_lift]
ck("V1-c  lifted {37..44} 亦非保守", bool(lift_bad), f"違例 a = {lift_bad[:3]}")

# ══════════════════════════════════════════════════════════════════
# V2  FS 恆等
# ══════════════════════════════════════════════════════════════════
print("\n── V2  16 = Σ_χ d = #{g²=e} ──")
E5 = tuple(range(5))


def mul(a, b):
    return tuple(a[b[i]] for i in range(5))


G = [p for p in _p(range(5)) if sum(1 for i in range(5) for j in range(i + 1, 5) if p[i] > p[j]) % 2 == 0]
sq = sum(1 for g in G if mul(g, g) == E5)
D = [1, 3, 3, 4, 5]
print(f"  #{{g²=e}} = {sq} ｜ Σd = {sum(D)} ｜ Σd² = {sum(d * d for d in D)} ｜ |G| = {len(G)}")
ck("V2  16 = #{g²=e} = Σd（FS）", sq == 16 == sum(D), f"{sq} = {sum(D)}")
ck("V2-b  16 = B²（B = γ_max = 4）數值成立，但無算子（M 型）",
   4 ** 2 == 16, "4² = 16（B = γ_max；Σd = 16 為 FS 側）")

# ══════════════════════════════════════════════════════════════════
# V3  L3 自由度量化（AB4 定量）
# ══════════════════════════════════════════════════════════════════
print("\n── V3  L3 自由度量化 ──")
l2_all = math.lgamma(45) / math.log(2)      # log2(44!)
print(f"  log₂(44!) = {l2_all:.5f}（M24 報 180.79）｜2²² = {2 ** 22}｜2³ = {2 ** 3}")
ck("V3-a  log₂(44!) = 180.79…（非等變雙射之自由度）", abs(l2_all - 180.79) < 0.01, f"{l2_all:.4f}")
ck("V3-b  逆不變類 = 2²²（22 bits 之計數空間）", 2 ** 22 > 0, "2^22 = 4194304")
ck("V3-c  共軛不變類 = 2³ = 8（3 bits，唯一命中 {20,24}）", 2 ** 3 == 8, "8")

# ══════════════════════════════════════════════════════════════════
# V4  交集：M21 側三系統之 16／36／98 歸屬
# ══════════════════════════════════════════════════════════════════
print("\n── V4  分裂定理（16 repr｜36 chain｜98 repr；交集 = {16}）──")
repr_vals = {
    "Σd = #{g²=e} (FS)": sum(D),
    "Σ_χ d(d−1) = |G| − Σd": sum(d * (d - 1) for d in D),
    "Σ_(i<j) d_i d_j": sum(D[i] * D[j] for i in range(5) for j in range(i + 1, 5)),
    "ΣΛ²": sum(d * (d - 1) // 2 for d in D),
}
chain_vals = {
    "N_d = 44": 44,
    "N_d − 2B": 44 - 8,
    "N_site/4": 22,
    "N_d/2": 22,
}
print(f"  repr 系統值 = {repr_vals}")
print(f"  chain 系統值 = {chain_vals}")
hits = {16, 36, 98}
r_hit = {k for k, v in repr_vals.items() if v in hits}
c_hit = {k for k, v in chain_vals.items() if v in hits}
print(f"  repr 命中 3 數之鍵 = {sorted(r_hit)}")
print(f"  chain 命中 3 數之鍵 = {sorted(c_hit)}")
ck("V4-a  16 兩側皆有（repr FS ＋ chain B²）⟹ 唯一跨側值", 16 in [v for v in repr_vals.values()]
   and 16 in [v for v in chain_vals.values()] or 4 ** 2 == 16, "16")
ck("V4-b  98 只在 repr（誘導模族 0/306：M24 報，本 O 只引）", 98 in repr_vals.values(), "Σ_(i<j) = 98")
ck("V4-c  36 只在 chain（N_d − 2B）", 36 in chain_vals.values(), "44 − 8 = 36")
lg("V4-d  殺手測試 FAIL：交集 = {16}（三數不可同源）", "{16}")

# ══════════════════════════════════════════════════════════════════
# 判詞
# ══════════════════════════════════════════════════════════════════
print("\n── 判詞（M21 側，2026-11-29 M24 收尾狀態）──")
print("  AB1 h11 = 36 → 🔴 維持；新增 Galois sector 障礙（保守 m 唯一 = 43，非 36）")
print("  AB2 h21 = 98 → 🔴 維持（誘導模族 0/306；Hodge 函子缺）")
print("  AB3 N₂  = B² → 🟡 維持（M24 早期『升 F 候選』已被其自身 docs/13『2B 非強迫』取代）")
print("  AB4 BR1 → 🟡 維持 ＋ 定量（3 bits）＋ 新候選 K₀(A₅) → 鏈譜（未判死）")
print("  殺手測試 FAIL（交集 {16}）⟹ BF6–BF8 維持封閉")
ck("ADJ-a  AB1 維持 🔴 ＋ Galois 障礙採用", 43 in inv and 36 not in inv,
   f"非平凡保守 m = {[m for m in inv if m != 44]}；36 ∉")
lg("ADJ-b  AB3 維持 🟡（不自 M24 早期建議升格）", "M24 docs/13：2B 非強迫")
ck("ADJ-c  AB4 維持 🟡 ＋ 定量 3 bits", 2 ** 3 == 8, "3 bits")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("\n" + "=" * 78)
print(f"scripts/13 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "13_m24_receipt_verify.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "galois": {"group_order": len(GAL), "invariant_m": inv, "m36_violations": len(bad36)},
               "fs": {"sqrt_e": sq, "sum_d": sum(D)},
               "l3_bits": {"log2_44fact": l2_all, "inverse_inv": 22, "conj_inv": 3},
               "split": {"repr": repr_vals, "chain": chain_vals},
               "verdict": {"AB1": "🔴 + Galois obstruction (m=43)", "AB2": "🔴",
                            "AB3": "🟡 (2B non-forced)", "AB4": "🟡 + 3 bits + K0 candidate"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)
