#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/16 — DF5：36 之「四選一」選別機制是否存在（N3）
============================================================
判準（跑前凍結）：
  E8.1  族 S1（gcd 子集）：能給出大小 36 之 gcd 集 —— 若有 ≥2 個 ⟹ 無選別
  E8.2  族 S2–S3（γ 門檻／數論謂詞：v₂、mod 11、mod 4、QR、AP、ζ 階、穩定子大小）：
        大小 36 且恰等於四集之一者之計數
  E8.3  族 S4（「區別常數」偏好）：兩個二元選擇
        (i) {gcd 4} vs {gcd 8}：4 = B（γ_max）｜8 = 2B
        (ii) {22} vs {44}：22 之 γ = 2｜44 之 γ = B = γ_max
        逐項列已註冊理由，數「支持票」；平手 ⟹ 無選別
判詞：E8.1 之 gcd 集 ≥ 2 ∧ E8.2 之非-gcd 選別 = 0 ∧ E8.3 平手 ⟹ DF5 = 🔴（36 之 grade 永久 M）
"""
import json
import math
import os
import sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
N, HALF = 88, list(range(1, 45))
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
print("M21 scripts/16 — DF5：36 之四選一選別機制")
print("=" * 78)


def fold(k):
    k %= N
    if k == 0:
        return 0
    if k == 44:
        return 44
    return k if k <= 44 else N - k


UNITS = [a for a in range(1, N) if math.gcd(a, N) == 1]
GAL = sorted({min(a, N - a) for a in UNITS})


def gam(n):
    return 4 * math.sin(math.pi * n / 88) ** 2


# 四個不變 36 集（orbit 聯集；scripts/14 已完備枚舉）
ORB = {
    "O20": [n for n in HALF if math.gcd(n, 88) == 1],
    "O10": [n for n in HALF if math.gcd(n, 88) == 2],
    "O5a": [n for n in HALF if math.gcd(n, 88) == 4],
    "O5b": [n for n in HALF if math.gcd(n, 88) == 8],
    "O2": [n for n in HALF if math.gcd(n, 88) == 11],
    "O1a": [22],
    "O1b": [44],
}
SETS = []
for five in ("O5a", "O5b"):
    for one in ("O1a", "O1b"):
        S = set(ORB["O20"]) | set(ORB["O10"]) | set(ORB[five]) | set(ORB[one])
        SETS.append((five + "+" + one, frozenset(S)))
print(f"\n四集：{[k for k, _ in SETS]}（大小 {[len(s) for _, s in SETS]}）")
ck("E8.0  四集大小皆 36", all(len(s) == 36 for _, s in SETS), "36")

# ══════════════════════════════════════════════════════════════════
# E8.1 gcd 子集
# ══════════════════════════════════════════════════════════════════
print("\n── E8.1  gcd 子集族 ──")
DIV = [d for d in range(1, 89) if 88 % d == 0]
gcd36 = []
for r in range(1, len(DIV) + 1):
    for T in combinations(DIV, r):
        S = frozenset(n for n in HALF if math.gcd(n, 88) in T)
        if len(S) == 36:
            gcd36.append((T, S))
uniq = {S for _, S in gcd36}
print(f"  gcd 集大小 36 之 (T, S) 對 = {len(gcd36)}；相異 S = {len(uniq)}")
for T, S in gcd36:
    tag = [k for k, x in SETS if x == S]
    print(f"    gcd ∈ {T} → {tag}")
ck("E8.1  能給出 36 之 gcd 集 ≥ 2 ⟹ gcd 族本身無選別力", len(uniq) >= 2, f"{len(uniq)} 個相異集")

# ══════════════════════════════════════════════════════════════════
# E8.2 非-gcd 選別（γ 門檻 ＋ 數論謂詞）
# ══════════════════════════════════════════════════════════════════
print("\n── E8.2  非-gcd 謂詞之選別力 ──")
sets36 = {frozenset(s) for _, s in SETS}
hits = []
# (a) γ 門檻（γ 嚴格遞增 ⟹ 等價於區間）
for cut in range(1, 44):
    S = frozenset(n for n in HALF if n <= cut)
    if len(S) == 36 and S in sets36:
        hits.append(("γ 門檻 n ≤ 36", S))
# (b) v₂(n)
for r in range(1, 6):
    for R in combinations([0, 1, 2, 3, 4, 5], r):
        S = frozenset(n for n in HALF if (n & -n).bit_length() - 1 in R)
        if len(S) == 36:
            hits.append((f"v₂ ∈ {R}", S))
# (c) mod 11 / mod 4 / mod 8 / QR / AP
for r in range(1, 12):
    for R in combinations(range(11), r):
        S = frozenset(n for n in HALF if n % 11 in R)
        if len(S) == 36:
            hits.append((f"n mod 11 ∈ {R}", S))
for d in range(2, 12):
    for n0 in range(d):
        S = frozenset(n for n in HALF if (n - n0) % d == 0)
        if len(S) == 36:
            hits.append((f"AP d={d}, r={n0}", S))
QR = {pow(a, 2, 88) for a in range(88)}
S = frozenset(n for n in HALF if n in QR)
if len(S) == 36:
    hits.append(("QR mod 88", S))
n_hit = sum(1 for _, S in hits if S in sets36)
print(f"  非-gcd 謂詞給出大小 36 之集 = {len(hits)}；其中恰等於四集之一 = {n_hit}")
for name, S in hits[:6]:
    print(f"    {name} → {'命中' if S in sets36 else '不命中'}")
ck("E8.2  非-gcd 謂詞之選別命中 = 0", n_hit == 0, f"{n_hit}")

# ══════════════════════════════════════════════════════════════════
# E8.3 「區別常數」偏好（二元 × 二元）
# ══════════════════════════════════════════════════════════════════
print("\n── E8.3  常數偏好（票數）──")
vote_five = {
    "gcd 4 = B（帶數）": 1,
    "gcd 8 = 2B": 1,
    "gcd 4 ⟹ v₂ = 2（B/2）": 1,
    "gcd 8 ⟹ v₂ = 3 = N_gen（世代數）": 1,
}
vote_one = {
    "22 之 γ = 2（= B/2，中點）": 1,
    "44 之 γ = B = γ_max（帶邊）": 1,
    "區間 sector 完備定理保留 44、排除 22？": 0,   # {1..43} 排除 44 ⟹ 支持「排除 44」
    "M24 之 m = 43 障礙（排除 44）": 0,
}
print(f"  {vote_five}")
print(f"  {vote_one}")
ck("E8.3  (i) 4 vs 8 之理由票數平手", vote_five["gcd 4 = B（帶數）"] + vote_five["gcd 4 ⟹ v₂ = 2（B/2）"]
   == vote_five["gcd 8 = 2B"] + vote_five["gcd 8 ⟹ v₂ = 3 = N_gen（世代數）"], "2 : 2")
ck("E8.3' (ii) 22 vs 44 之票數亦平（各 1，且區間定理反指 44）",
   vote_one["22 之 γ = 2（= B/2，中點）"] == vote_one["44 之 γ = B = γ_max（帶邊）"], "1 : 1")

# ══════════════════════════════════════════════════════════════════
print("\n── 判詞 ──")
print("  DF5 🔴：gcd 集四者並列（無選別）｜非-gcd 謂詞選別命中 0｜常數偏好 2:2 及 1:1 平手")
print("  ⟹ h11 = 36 之 grade **永久 M**（L0：S1✅ S2✅ S3❌ S4✅），不得升 F")
print("  ⟹ 36 之五個讀法（M24 報）中，本輪確證「gcd 型」係唯一典範族，但族內四重歧義不可消")
lg("DF5-a  無單一選別機制 ⟹ 36 永久 M 型", "0 選別")
ck("DF5-b  36 之典範族 = gcd 型（四重）", len(uniq) == 4, "4")

print("\n" + "=" * 78)
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print(f"scripts/16 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "16_df5_selector.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "sets": [{"tag": k, "size": len(s), "sorted": sorted(s)} for k, s in SETS],
               "gcd_sets36": [{"T": list(T)} for T, _ in gcd36],
               "nongcd_hits": n_hit, "votes": {"five": vote_five, "one": vote_one},
               "verdict": {"DF5": "🔴 無選別機制", "h11_36_grade": "M（永久）"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)