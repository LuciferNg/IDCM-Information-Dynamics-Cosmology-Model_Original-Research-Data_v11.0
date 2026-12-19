#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/21 — AB3 之推翻核證（M24 2026-12-03T18:17 之裁定：A 型）
===================================================================
入站：M24 → M21，ref m24/docs/30_ab3_l0_s1_verdict.md
判準（跑前寫死於本 docstring）：
  E12.1  廣族 𝒢 = 全部正整數多重集 d（非遞增）使 Σd² = n，n = 1..120（不含 target）
         對每件：s = Σd、k = |d|、N_d = n − s、L = s − k、B = N_d / L（要求 L > 0、N_d > 0）
         測 B² = s（整數式 N_d² = s·L²）；E12.1a 記 |𝒢|；E12.1b 記命中數 n_hit
  E12.2  反例核：S₃ 之度集 {1,1,2}（n = 6）必為命中 ⟹ 「唯一刻畫 A₅」於真群層否證
  E12.3  「target-fitted」核：把族固定為 n = 60 時命中 = 1；但 n = 60 恰係 |A₅| ⟹ 該限制即 fitting
         量化：n ≤ 120 內有命中之 n 值集合 N*；60 只係其中一員
  E12.4  L0 分級：S1 ✗（LHS 係兩計數泛函之比值，無獨立結構身份）⟹ A 型
判決：E12.1b ≥ 2 且 E12.2 成立 ⟹ AB3 由「F 候選」降為 **A 型**（本 O 判詞更正）
"""
import json
import math
import os
import sys
from fractions import Fraction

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
print("M21 scripts/21 — AB3 推翻核證（M24 裁定：A 型）")
print("=" * 78)


def multisets_sq(total, max_d=None, pref=None):
    if max_d is None:
        max_d = int(math.isqrt(total))
    if pref is None:
        pref = []
    if total == 0:
        yield tuple(pref)
        return
    for d in range(min(max_d, int(math.isqrt(total))), 0, -1):
        pref.append(d)
        yield from multisets_sq(total - d * d, d, pref)
        pref.pop()


NMAX = 120
objs = 0
hits = []
by_n = {}
for n in range(1, NMAX + 1):
    for d in set(multisets_sq(n)):
        s, k = sum(d), len(d)
        Nd, L = n - s, s - k
        objs += 1
        by_n.setdefault(n, 0)
        if L > 0 and Nd > 0 and Nd * Nd == s * L * L:
            B_num, B_den = Nd, L
            hits.append({"n": n, "d": list(d), "s": s, "k": k, "Nd": Nd, "L": L,
                         "B": (B_num / B_den if B_num % B_den else B_num // B_den)})
            by_n[n] += 1
print(f"\n  族 𝒢（Σd² = n ≤ {NMAX}，全部正整數多重集）：物件數 = {objs}")
ck("E12.1a  |𝒢| 記錄", objs > 0, f"{objs}")
print(f"  命中 B² = s 之物件數 n_hit = {len(hits)}")
ck("E12.1b  n_hit ≥ 2（M24 報 45；本檔獨立重算）", len(hits) >= 2, f"{len(hits)}")

# 命中之 n 值分佈
ns = sorted({h["n"] for h in hits})
cnt = {n: by_n[n] for n in ns}
print(f"  命中所分佈之 n 值（n: 件數）= {cnt}")
ck("E12.1c  n = 60 只係其中一個命中 n（非唯一）", 60 in ns, f"命中 n 集合 = {ns}")

# ── E12.2 S₃ 反例 ──
print("\n── E12.2  S₃（真群）反例 ──")
s3 = {"n": 6, "d": [2, 1, 1]}
s, k = 4, 3
Nd, L = 6 - s, s - k
print(f"  S₃ 度集 {s3['d']}：n = 6（= Σd² = 1+1+4）、s = {s}、k = {k}、N_d = {Nd}、L = {L}")
print(f"  判據：N_d² = s·L² ⟹ {Nd}² = {Nd*Nd} vs {s}·{L}² = {s} ⟹ {'成立' if Nd*Nd == s*L*L else '不成立'}")
print(f"  B = N_d / L = {Nd}/{L} = {Nd//L}；B² = {(Nd//L)**2} = s = {s} ✓")
ck("E12.2  S₃ 亦滿足 B² = s ⟹ 「唯一刻畫 A₅」於真群層否證",
   Nd * Nd == s * L * L, f"S₃: N_d = {Nd}, L = {L}, B = {Nd//L}")
ck("E12.2b  S₃ 之 B = 2 = √s（與 A₅ 之 B = 4 同構型）", Nd // L == int(math.isqrt(s)), "B = 2")

# ── E12.3 target-fitted 核 ──
print("\n── E12.3  「target-fitted」審計 ──")
hits60 = [h for h in hits if h["n"] == 60]
print(f"  固定 n = 60（= |A₅|）之命中 = {len(hits60)}：{[h['d'] for h in hits60]}")
ck("E12.3a  固定 n = 60 時命中 = 1（複現本 O 第九輪結果）", len(hits60) == 1,
   f"{[h['d'] for h in hits60]}")
ck("E12.3b  但 n = 60 恰係 |A₅| ⟹ 該族限制即 target-fitting（族以目標群階參數化）",
   len(ns) > 1, f"命中 n 值 {len(ns)} 個：{ns}")
B_set = sorted({h["B"] for h in hits})
print(f"  命中之 B 值集合 = {B_set}（M24 報 B = √s ∈ 2..6）")
ck("E12.3c  B 值非唯一（≥2 個）⟹ 無「A₅ 專屬」之 B", len(B_set) >= 2, str(B_set))

# ── E12.4 L0 分級 ──
print("\n── E12.4  L0 分級（依 M24 之 S1–S4）──")
grade = {
    "S1 範疇化": "✗ LHS = N_d/L 係兩計數泛函之比值（無獨立結構身份）；RHS = Σd 係 FS 值 ⟹ 兩邊不同範疇，claim 非自然變換",
    "S2 非恆等": "△ 於固定 n 之族非恆等；於廣族非平凡但多解",
    "S3 強迫": "✗ 族一放寬即多解（n_hit ≥ 2）",
    "S4 等變": "✅ 全為群不變量",
}
for kk, v in grade.items():
    print(f"  {kk}: {v}")
lg("E12.4  ¬S1 ⟹ A 型（非 F、非 M）", "A")

print("\n── 判詞 ──")
print("  AB3 由「🟢 F 候選（1/178）」降為 **🔴 A 型**：")
print("    · 本 O 第九輪之族 𝔇 以 Σd² = 60 參數化，而 60 = |A₅| ⟹ **target-fitted**（方法錯誤）")
print("    · 廣族（n ≤ 120）命中 ≥ 2，且真群 S₃（{1,1,2}）亦命中 ⟹ 無「唯一刻畫」")
print("    · L0：S1 ✗ ⟹ A 型；可保留之表述 =「族受限（n = |G|）下之局部唯一性」，須附 S₃ 反例")
print("  ⟹ 本 O 接受 M24 之裁定；AB3 殘項狀態改回 🔴（並記錄方法錯誤）")

print("\n" + "=" * 78)
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print(f"scripts/21 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "21_ab3_refutation.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "family": {"nmax": NMAX, "objects": objs, "hits": len(hits),
                          "hit_n_values": ns, "hit_B_values": B_set,
                          "hits_thirty": [h for h in hits if h["n"] <= 30]},
               "s3_counterexample": {"dimset": [2, 1, 1], "n": 6, "s": 4, "k": 3,
                                     "Nd": Nd, "L": L, "B": Nd // L},
               "l0": grade,
               "verdict": {"AB3": "🔴 A 型（本 O 第九輪之 1/178 係 target-fitted）",
                            "accepted_from": "M24 docs/30（2026-12-03T18:17）"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)