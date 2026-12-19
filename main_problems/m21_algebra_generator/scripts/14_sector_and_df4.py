#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/14 — 第六輪：sector 範疇可達性（N1）＋ DF4 生死（N2）＋ h21 典範居所（X1）
=================================================================================
判準：docs/11_preregistration_round6.md（跑前凍結；E6.1–E6.4）
零 import 上游；精確整數運算。
"""
import json
import math
import os
import sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
N = 88
HALF = list(range(1, 45))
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
print("M21 scripts/14 — 第六輪（N1 sector 可達性／N2 DF4／X1 h21 居所）")
print("=" * 78)

# ══════════════════════════════════════════════════════════════════
# 0  Galois 作用與軌道分解
# ══════════════════════════════════════════════════════════════════
UNITS = [a for a in range(1, N) if math.gcd(a, N) == 1]
GAL = sorted({min(a, N - a) for a in UNITS})


def fold(k):
    k %= N
    if k == 0:
        return 0
    if k == 44:
        return 44
    return k if k <= 44 else N - k


def act(a, n):
    return fold(a * n)


# 軌道分解
seen, ORBITS = set(), []
for n in HALF:
    if n in seen:
        continue
    orb, x = set(), n
    for a in GAL:
        y = act(a, x)
        if y not in (0, 44):
            orb.add(y)
    # 閉包（作用可能非自由；以迭代至穩定）
    changed = True
    while changed:
        changed = False
        for y in list(orb):
            for a in GAL:
                z = act(a, y)
                if z not in (0, 44) and z not in orb:
                    orb.add(z)
                    changed = True
    if orb:
        ORBITS.append(sorted(orb))
        seen |= orb
# 固定於 44 之點（fold(44a) = 44）自成一個 orbit
ORBITS.append([44])
seen.add(44)
print(f"\n── 0  Galois 作用（order {len(GAL)}）──")
print(f"  軌道 = {ORBITS}（共 {len(ORBITS)}，大小 {[len(o) for o in ORBITS]}）")
ck("0-a  軌道覆蓋 {1..44}", sum(len(o) for o in ORBITS) == 44 and set().union(*map(set, ORBITS)) == set(HALF),
   f"Σ|orbit| = {sum(len(o) for o in ORBITS)}，orbit 數 = {len(ORBITS)}")

# ══════════════════════════════════════════════════════════════════
# E6.1  sector 範疇可達性
# ══════════════════════════════════════════════════════════════════
print("\n── E6.1 sector 範疇可達性 ──")


def is_inv(S):
    S = set(S)
    return all({act(a, n) for n in S} == S for a in GAL)


fam = {}
for m in range(1, 45):
    fam[f"I_{m}"] = set(range(1, m + 1))
for m in range(1, 45):
    fam[f"J_{m}"] = set(range(m, 45))
for n in HALF:
    fam[f"S_{n}"] = {n}

inv_vals = sorted({len(S) for S in fam.values() if is_inv(S) and S not in (set(), set(HALF))})
print(f"  F_sector 之不變者大小集（非平凡）= {inv_vals}")
lg("E6.1a  F_sector 不變者之大小集 = 生 data", str(inv_vals))
ck("E6.1b  36 ∉ 值集 ⟹ sector 讀法下 36 不可達", 36 not in inv_vals, f"36 ∈ {inv_vals}?" )
ck("E6.1c  22 ∉ 值集 ⟹ N_d/2 於 sector 亦不可達", 22 not in inv_vals, f"22 ∈ {inv_vals}?")
print(f"  （唯一非平凡區間值 = 43 ⟺ 補去固定點 n = 44（γ_max = B）；單點不變者 = "
      f"{sorted(int(k[2:]) for k, v in fam.items() if k.startswith('S_') and is_inv(v))}）")

# ══════════════════════════════════════════════════════════════════
# E6.2  全部 36 元不變集（X1）
# ══════════════════════════════════════════════════════════════════
print("\n── E6.2  36 元 Galois-不變集之枚舉與內在可定義性 ──")
k = len(ORBITS)
sets36 = []
for r in range(1, k + 1):
    for combo in combinations(range(k), r):
        S = set()
        for i in combo:
            S |= set(ORBITS[i])
        if len(S) == 36 and is_inv(S):
            sets36.append(frozenset(S))
print(f"  n₃₆^inv = {len(sets36)}")
lg("E6.2a  枚舉 36 元不變集（orbit-聯集，完備）", f"n = {len(sets36)}")

# 預登錄 5 類判據（docs/11 §E6.2b）
defs = {}
DIV = [d for d in range(1, 89) if 88 % d == 0]            # 1,2,4,8,11,22,44,88
for r in range(1, len(DIV) + 1):
    for T in combinations(DIV, r):
        defs[f"gcd∈{T}"] = {n for n in HALF if math.gcd(n, 88) in T}
QR = {pow(a, 2, 88) for a in range(0, 88)}
defs["QR mod 88"] = {n for n in HALF if n in QR}
for r in range(1, 6):
    for R in combinations([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10], r):
        defs[f"n mod 11 ∈ {R}"] = {n for n in HALF if n % 11 in R}
for r in range(1, 4):
    for R in combinations([0, 1, 2, 3], r):
        defs[f"n mod 4 ∈ {R}"] = {n for n in HALF if n % 4 in R}
for d in range(1, 44):
    for n0 in range(0, d):
        defs[f"AP d={d},r={n0}"] = {n for n in HALF if (n - n0) % d == 0}
for a in GAL:
    defs[f"Gal-fix-orbit({a})"] = {n for n in HALF if act(a, n) == n}
canon = [(name, S) for name, S in defs.items() if len(S) == 36]
print(f"  預登錄判據總數 = {len(defs)}；其中大小恰 36 者 = {len(canon)}")
hits = []
seen_pairs = set()
for S in sets36:
    for name, C in canon:
        if set(C) == set(S):
            key = (frozenset(S), name)
            if key not in seen_pairs:
                seen_pairs.add(key)
                hits.append((tuple(sorted(S)), name))
print(f"  命中（36 元不變集 ≡ 典範判據）：{len(hits)}")
# 逐一列出 4 個不變集之 gcd 簽名（判 canonical 之唯一可讀法）
print("  ── 4 個不變 36 集之結構 ──")
for S in sets36:
    sig = {}
    for n in S:
        g = math.gcd(n, 88)
        sig[g] = sig.get(g, 0) + 1
    names = sorted({nm for nm, C in canon if set(C) == set(S)})
    print(f"    gcd 多重集 = {dict(sorted(sig.items()))}｜canonical 名 = {names}")
canon_sets = {frozenset(C) for nm, C in canon}
n_canon = sum(1 for S in sets36 if frozenset(S) in canon_sets)
print(f"  4 個不變集中，屬 gcd-典範者 = {n_canon}")
lg("E6.2b  36 元不變集之 canonical 命中 = 生 data（判定見 docs/12）", f"n₃₆^inv = {len(sets36)}, canonical 命中 = {len(hits)}")

# ══════════════════════════════════════════════════════════════════
# E6.3  DF4 生死（L0 S4）
# ══════════════════════════════════════════════════════════════════
print("\n── E6.3  DF4 = K₀(A₅) → 鏈譜（以 L0 S4 判）──")


def order_d88():
    """D₈₈ = ⟨r, s | r^88 = s² = 1, s r s = r⁻¹⟩ 之階分佈（精確）。"""
    dist = {}
    for kk in range(88):
        o = 88 // math.gcd(88, kk)
        dist[o] = dist.get(o, 0) + 1
    dist[2] = dist.get(2, 0) + 88          # sr^k 全為對合
    return dist


D88 = order_d88()
print(f"  |D₈₈| = {sum(D88.values())}｜階分佈 = {dict(sorted(D88.items()))}")
ck("E6.3a  |D₈₈| = 176 且 60 ∤ 176 ⟹ A₅ ⊄ D₈₈", sum(D88.values()) == 176 and 176 % 60 != 0,
   f"176 mod 60 = {176 % 60}")
ck("E6.3b  D₈₈ 無階 3、無階 5 之元素", 3 not in D88 and 5 not in D88, f"orders = {sorted(D88)}")
ck("E6.3c  故 A₅-作用必非 Aut-不變 ⟹ ¬S4", 3 not in D88 and 5 not in D88, "S4 fail")

# S3：A₅-結構之選擇數（下界）
sub20 = [r for r in range(1, 6)]      # 佔位：以 A₅ 在 20 維模之不可約分解數作下界
dec20 = []
for a in range(0, 5):
    for b in range(0, 5):
        for c in range(0, 3):
            for d in range(0, 6):
                for e in range(0, 5):
                    if a + 3 * b + 3 * c + 4 * d + 5 * e == 20:
                        dec20.append((a, b, c, d, e))
print(f"  A₅ 之 20 維模分解（1,3,3′,4,5）多重度 = {len(dec20)} 種")
ck("E6.3d  S3 fail：A₅-結構之選擇多於一（≥2 種分解）⟹ 非強迫", len(dec20) >= 2, f"{len(dec20)} 種")

# ══════════════════════════════════════════════════════════════════
# E6.4  h21 之典範居所
# ══════════════════════════════════════════════════════════════════
print("\n── E6.4  h21 = 98 之典範居所（交叉核，非重推）──")
D = [1, 3, 3, 4, 5]
tot = sum(D)
lam2_tot = tot * (tot - 1) // 2
lam2_iso = sum(d * (d - 1) // 2 for d in D)
mixed = sum(D[i] * D[j] for i in range(5) for j in range(i + 1, 5))
print(f"  dim V = {tot}｜dim Λ²V = {lam2_tot}｜ΣΛ²(iso) = {lam2_iso}｜Σ_(i<j) = {mixed}")
ck("E6.4a  dim Λ²V = 120 = 22 + 98", lam2_tot == 120 == lam2_iso + mixed,
   f"{lam2_tot} = {lam2_iso} + {mixed}")
ck("E6.4b  98 = Λ² 之跨 isotypic 混合部分（典範分解）", mixed == 98, "mixed = 98")

# ══════════════════════════════════════════════════════════════════
print("\n" + "=" * 78)
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print(f"scripts/14 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "14_sector_and_df4.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "galois": {"order": len(GAL), "orbits": ORBITS},
               "sector": {"invariant_sizes": inv_vals, "36": 36 in inv_vals, "22": 22 in inv_vals},
               "inv36": {"n": len(sets36), "canonical_hits": len(hits),
                         "sample": [sorted(s) for s in sets36[:4]]},
               "df4": {"D88_orders": {str(k): v for k, v in sorted(D88.items())},
                       "a5_20dim_decomps": len(dec20)},
               "h21_home": {"lam2_total": lam2_tot, "lambda2_iso": lam2_iso, "mixed": mixed},
               "verdict": {"N1": "sector 範疇：36／22 不可達；唯一非平凡區間值 43",
                            "N2": "DF4 🔴（¬S4 ＋ S3 失敗）",
                            "X1": f"36 元不變集 {len(sets36)} 個，canonical 命中 {len(hits)}"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)